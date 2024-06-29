
# Andrew Marino | whenever he wrote this

import argparse
import math
import nifgen
import sys
import time
import numpy as np
import random
import PySimpleGUI as sg
from multiprocessing import Process, freeze_support
from scipy.stats import poisson
from os.path import isfile

# Global defaults
all_threads = []
_real_laser_poisson_lambda = 20
_real_laser_gauss_stddev = 0.1
_delta_comb_peaks = 20
_single_gauss_pos = 0.5
_single_gauss_stddev = 0.1
_samp_rate = 8000000
_samp_per_pulse = 10000
_rise_time = 10
_decay_time = 100
_cdffile = 'None yet'
_default_gain = 0.1


# Initial GUI creation
def make_GUI(args):
    # Tab layout must be done first
    modes_layout = modes()

    # Window layout
    layout = [
        [sg.Button('Start Output', key='output'), sg.Button('Save current settings', key='save_button')],
        [sg.Button('Exit Software'), sg.Button('Admin menu')],
        [sg.Text(text='Gain:'), sg.Input(_default_gain, justification='center', key='gain'),
         sg.Button('Ok', key='gain_update')],
        [sg.Checkbox('Exponential timing', default=False, key='timing_mode')],
        [sg.Text('Mode Selection and Options', font='bold')],
        [sg.TabGroup(modes_layout, enable_events=True, key='mode_select')],
        [sg.Text(text='Errors:'), sg.Text('None yet!', key='errors')],
        [sg.Text('FGEN name:'), sg.Input(args.resource_name, key='resource'), sg.Button('Ok', key='resource_update')],
        [sg.Text('Sample rate (Hz):'), sg.Input(args.sample_rate, key='sample_rate'),
         sg.Button('Ok', key='rate_update')],
        [sg.Text('Expected samples between events (exponential only):'), sg.Input(10000, key='exp_scale'),
         sg.Button('Ok', key='scale_update')],  # False: constant Hz, True: Exponential timing distribution
        [sg.Text('Rise time (samples):'), sg.Input(_rise_time, key='rise_time'), sg.Button('Ok', key='rise_update')],
        [sg.Text('Decay time (samples):'), sg.Input(_decay_time, key='decay_time'),
         sg.Button('Ok', key='decay_update')],
        [sg.Text('Samples per Pulse:'), sg.Input(_samp_per_pulse, key='samp_per_pulse'),
         sg.Button('Ok', key='pulse_len_update')]
    ]

    # Make window and hide admin menu
    window = sg.Window('Controls', layout, grab_anywhere=True, element_justification='center', finalize=True)
    window['resource'].hide_row()
    window['sample_rate'].hide_row()
    window['rise_time'].hide_row()
    window['decay_time'].hide_row()
    window['samp_per_pulse'].hide_row()
    window['exp_scale'].hide_row()

    # Load previous settings
    if isfile(r'fgen_settings.txt'):
        window.load_from_disk('fgen_settings.txt')
    else:
        print('No settings file found, using defaults')
    return window


# Different output modes, separate sections for layouts
def modes():
    given_cdf = sg.Tab(
        layout=[
            [sg.Text('File chosen:'), sg.Text(_cdffile, key='cdffile'),
             sg.FileBrowse(key='cdffile_browser', target='cdffile'), sg.Button('Ok', key='cdffile_update')]
        ],
        title='CDF from file'
    )

    realistic_laser = sg.Tab(layout=[
        [sg.Text('Poissonian Lambda:'), sg.Input(_real_laser_poisson_lambda, key='real_laser_poisson_lambda'),
         sg.Button('Ok', key='laser_poisson_update')],
        [sg.Text('Std. dev. of laser peaks:'), sg.Input(_real_laser_gauss_stddev, key='real_laser_gauss_stddev'),
         sg.Button('Ok', key='laser_gauss_update')]
    ],
        title='Realistic Laser')

    delta_comb = sg.Tab(layout=[
        [sg.Text('Number of Peaks:'), sg.Input(_delta_comb_peaks, key='delta_comb_peaks'),
         sg.Button('Ok', key='delta_comb_update')]
    ],
        title='Delta Comb')

    single_gauss = sg.Tab(layout=[
        [sg.Text('Position (float b/w 0 and 1):'), sg.Input(_single_gauss_pos, key='single_gauss_pos'),
         sg.Button('Ok', key='gauss_pos_update')],
        [sg.Text('Std. dev.:'), sg.Input(_single_gauss_stddev, key='single_gauss_stddev'),
         sg.Button('Ok', key='gauss_stddev_update')]
    ],
        title='Single Gaussian')

    modes_layout = [[given_cdf, realistic_laser, delta_comb, single_gauss]]

    return modes_layout


# GUI manager
def update_GUI(window, event, values, args):
    if event == 'output':
        if window['output'].get_text() == 'Start Output':
            window['output'].update(text='Stop Output')
            print('Starting')
            sg.popup_auto_close('All settings will be applied as they are now: restart output to change settings.',
                                title='Alert', non_blocking=True, auto_close_duration=10)
            return 'start'
        else:
            window['output'].update(text='Start Output')
            print('Stopping')
            return 'stop'
    elif event == 'Exit Software' or event == sg.WIN_CLOSED:
        for thread in all_threads:
            thread.terminate()
        window.save_to_disk('fgen_settings.txt')
        print('Hasta la vista, baby.')
        exit()
    elif event == 'gain_update':
        try:
            f = float(values['gain'])
            if f < 0 or f > 20:
                raise ValueError
        except ValueError:
            window['errors'].update('Gain must be a float between 0 and 20', text_color='red')
            window['gain'].update(float(_default_gain))
    elif event == 'laser_gauss_update':
        try:
            f = float(values['real_laser_gauss_stddev'])
            if f < 0 or f > 1:
                raise ValueError
        except ValueError:
            window['errors'].update('Gauss std. dev. must be a float between 0 and 1', text_color='red')
            window['real_laser_gauss_stddev'].update(_real_laser_gauss_stddev)
    elif event == 'laser_poisson_update':
        try:
            f = float(values['real_laser_poisson_lambda'])
            if f < 1:
                raise ValueError
        except ValueError:
            window['errors'].update('Poissonian lambda must be a float greater than or equal to 1', text_color='red')
            window['real_laser_poisson_lambda'].update(_real_laser_poisson_lambda)
    elif event == 'delta_comb_update':
        try:
            f = int(values['delta_comb_peaks'])
            if f < 1:
                raise ValueError
        except ValueError:
            window['errors'].update('Number of peaks must be an int greater than 0', text_color='red')
            window['delta_comb_peaks'].update(_delta_comb_peaks)
    elif event == 'gauss_pos_update':
        try:
            f = float(values['single_gauss_pos'])
            if f < 0 or f > 1:
                raise ValueError
        except ValueError:
            window['errors'].update('Gauss position must be a float between 0 and 1', text_color='red')
            window['single_gauss_pos'].update(_single_gauss_pos)
    elif event == 'gauss_stddev_update':
        try:
            f = float(values['single_gauss_stddev'])
            if f < 0 or f > 1:
                raise ValueError
        except ValueError:
            window['errors'].update('Gauss std. dev. must be a float between 0 and 1', text_color='red')
            window['single_gauss_stddev'].update(_single_gauss_stddev)
    elif event == 'save_button':
        window.save_to_disk('fgen_settings.txt')
    elif event == 'Admin menu':
        window['resource'].unhide_row()
        window['sample_rate'].unhide_row()
        window['rise_time'].unhide_row()
        window['decay_time'].unhide_row()
        window['samp_per_pulse'].unhide_row()
        window['exp_scale'].unhide_row()
    elif event == 'resource_update':
        pass
    elif event == 'rate_update':
        try:
            f = int(values['sample_rate'])
            if f < 100000 or f > 40000000:
                raise ValueError
        except ValueError:
            window['errors'].update(f'Sample rate must be an int between 100k and 40M. Defaulting to {_samp_rate}.',
                                    text_color='red')
            window['sample_rate'].update(_samp_rate)
    elif event == 'rise_update':
        try:
            f = int(values['rise_time'])
            if f < 1 or f > int(_samp_per_pulse):
                raise ValueError
        except ValueError:
            window['errors'].update(
                f'Rise time must be an int less than the number of samples in a pulse. Defaulting to {_rise_time}.',
                text_color='red')
            window['rise_time'].update(_rise_time)
    elif event == 'decay_update':
        try:
            f = int(values['decay_time'])
            if f < 1 or f > int(_samp_per_pulse):
                raise ValueError
        except ValueError:
            window['errors'].update(
                f'Decay time must be an int less than the number of samples in a pulse. Defaulting to {_decay_time}.',
                text_color='red')
            window['decay_time'].update(_decay_time)
    elif event == 'pulse_len_update':
        try:
            f = int(values['samp_per_pulse'])
            sum_time = int(values['rise_time']) + int(values['decay_time'])
            if f < sum_time or f > 500000:
                raise ValueError
        except ValueError:
            window['errors'].update(
                f'Pulse len must be an int greater than the sum of the rise and decay times and less than 500k. Defaulting to {_samp_per_pulse}.',
                text_color='red')
            window['samp_per_pulse'].update(_samp_per_pulse)
    elif event == 'scale_update':
        try:
            f = float(values['exp_scale'])
            if f < 0:
                raise ValueError
        except:
            window['errors'].update(f'Delay must be a positive float.', text_color='red')
            window['exp_scale'].update(10000)
    return None


def validate_all(window, event, values, args):
    for item in window.element_list():
        if 'update' in str(item.key):
            print(item.key)
            update_GUI(window, item.key, values, args)


def laseramps(mu, gauss):
    # Highly unlikely but not impossible to have a peak at 3 lambda, so let's not break anything.
    # Generate an amplitude, and if we get something impossible, just start over.
    ampl = 5
    while ampl > 1:
        poiss_val = poisson.rvs(mu)
        poiss_spread = np.random.normal(poiss_val, gauss)
        ampl = poiss_spread / (3 * mu)
    return ampl


# Function to create a rising/decaying pulse
def create_waveform_data(values):
    ts = time.time()
    waveform_data = np.arange(int(values['samp_per_pulse']))
    decay_time = int(values['decay_time'])
    rise_time = int(values['rise_time'])
    waveform_data = np.multiply(np.exp(np.divide(waveform_data, -decay_time)),
                                np.subtract(1, np.exp(np.divide(waveform_data, -rise_time))))
    tf = time.time()
    # print(waveform_data, tf-ts)
    return np.divide(waveform_data, np.amax(waveform_data))


# Initialize and run AWG with given parameters
def gen_pulse_train(options, samples, gain, offset, gen_time, values):
    cdf = values['mode_select']
    waveform_data = create_waveform_data(values)
    number_of_pulses_in_mem = 100
    with nifgen.Session(resource_name=values['resource'], options=options) as session:
        session.output_mode = nifgen.OutputMode.ARB
        waveform = session.allocate_waveform(int(values[
                                                     'samp_per_pulse']) * number_of_pulses_in_mem)  # allocate space, in samples, for onboard memory and create waveform handle
        session.configure_arb_waveform(waveform_handle=waveform, gain=gain / 2,
                                       offset=offset)  # configure fgen to use the given waveform for generating
        session.streaming_waveform_handle = waveform

        # set sample rate
        # print('Sample rate initial:', session.arb_sample_rate)
        session.arb_sample_rate = int(values['sample_rate'])
        print('New sample rate:', session.arb_sample_rate)

        # CDF from file option
        if cdf == 'CDF from file':
            if not values['cdffile_browser'] == '':
                cdffile = values['cdffile_browser']
            else:
                print(r'No CDF file found, defaulting to C:\Users\CK014\Downloads\ortecCDF.csv')
                cdffile = r'C:\Users\CK014\Downloads\ortecCDF.csv'
            eV, amplitude = np.loadtxt(cdffile, delimiter=',', dtype=float).T

            # Normalize eV to 1 so that it doesn't throw a fit when you generate (numbers bigger than one will crash)
            # Largest value should always be last
            eV = np.divide(eV, eV[-1])

            # populate initial waveform
            for i in range(number_of_pulses_in_mem - math.floor(number_of_pulses_in_mem / 10)):
                amp = np.interp(random.random(), amplitude, eV)
                session.write_waveform(waveform_name_or_handle=waveform, data=np.multiply(waveform_data, amp))
            # run for set time
            start_time = time.time()
            with session.initiate():  # TODO: functionify the section to deal with amplitudes
                while time.time() - start_time < gen_time:
                    if session.streaming_space_available_in_waveform > samples:
                        amp = np.interp(random.random(), amplitude, eV)
                        session.write_waveform(waveform_name_or_handle=waveform, data=np.multiply(waveform_data, amp))
                        if values['timing_mode']:  # True: Exponential
                            delay = int(np.random.exponential(scale=float(values['exp_scale'])))
                            if delay > 3 * float(values['exp_scale']) or delay == 0:
                                delay = 1
                            delay_dat = np.zeros(delay)
                            session.write_waveform(waveform_name_or_handle=waveform, data=delay_dat)
                        else:  # False: Constant
                            pass

        # Realistic laser
        elif cdf == 'Realistic Laser':
            mu = float(values['real_laser_poisson_lambda'])
            gauss = float(values['real_laser_gauss_stddev'])
            # populate initial waveform
            for i in range(number_of_pulses_in_mem - math.floor(number_of_pulses_in_mem / 10)):
                amp = laseramps(mu, gauss)
                session.write_waveform(waveform_name_or_handle=waveform,
                                       data=np.multiply(waveform_data, random.uniform(0, 1)))
            # run for set time
            start_time = time.time()
            with session.initiate():
                while time.time() - start_time < gen_time:
                    if session.streaming_space_available_in_waveform > samples:
                        amp = laseramps(mu, gauss)
                        session.write_waveform(waveform_name_or_handle=waveform, data=np.multiply(waveform_data, amp))
                        if values['timing_mode']:  # True: Exponential
                            delay = int(np.random.exponential(scale=float(values['exp_scale'])))
                            if delay > 3 * float(values['exp_scale']) or delay == 0:
                                delay = 1
                            delay_dat = np.zeros(delay)
                            session.write_waveform(waveform_name_or_handle=waveform, data=delay_dat)
                        else:  # False: Constant
                            pass

        # Delta Comb
        elif cdf == 'Delta Comb':
            num_peaks = int(values['delta_comb_peaks'])
            # populate initial waveform
            for i in range(number_of_pulses_in_mem - math.floor(number_of_pulses_in_mem / 10)):
                amp = random.randint(1, num_peaks) / num_peaks
                session.write_waveform(waveform_name_or_handle=waveform,
                                       data=np.multiply(waveform_data, random.uniform(0, 1)))
            # run for set time
            start_time = time.time()
            with session.initiate():
                while time.time() - start_time < gen_time:
                    if session.streaming_space_available_in_waveform > samples:
                        amp = random.randint(1, num_peaks) / num_peaks
                        session.write_waveform(waveform_name_or_handle=waveform, data=np.multiply(waveform_data, amp))
                        if values['timing_mode']:  # True: Exponential
                            delay = int(np.random.exponential(scale=float(values['exp_scale'])))
                            if delay > 3 * float(values['exp_scale']) or delay == 0:
                                delay = 1
                            delay_dat = np.zeros(delay)
                            session.write_waveform(waveform_name_or_handle=waveform, data=delay_dat)
                        else:  # False: Constant
                            pass

        # Single Gaussian
        elif cdf == 'Single Gaussian':
            loc = float(values['single_gauss_pos'])
            gauss = float(values['single_gauss_stddev'])
            # populate initial waveform
            for i in range(number_of_pulses_in_mem - math.floor(number_of_pulses_in_mem / 10)):
                amp = np.random.normal(loc, gauss)
                if amp > 1 or amp < 0:
                    amp = 0
                session.write_waveform(waveform_name_or_handle=waveform, data=np.multiply(waveform_data, amp))
            # run for set time
            start_time = time.time()
            with session.initiate():
                while time.time() - start_time < gen_time:
                    if session.streaming_space_available_in_waveform > samples:
                        amp = np.random.normal(loc, gauss)
                        if amp > 1 or amp < 0:
                            amp = 0
                        session.write_waveform(waveform_name_or_handle=waveform, data=np.multiply(waveform_data, amp))
                        if values['timing_mode']:  # True: Exponential
                            delay = int(np.random.exponential(scale=float(values['exp_scale'])))
                            if delay > 3 * float(values['exp_scale']) or delay == 0:
                                delay = 1
                            delay_dat = np.zeros(delay)
                            session.write_waveform(waveform_name_or_handle=waveform, data=delay_dat)
                        else:  # False: Constant
                            pass


def _main(argsv):
    parser = argparse.ArgumentParser(description='Continuously generates an arbitrary waveform.',
                                     formatter_class=argparse.ArgumentDefaultsHelpFormatter)
    parser.add_argument('-n', '--resource-name', default='FGEN1',
                        help='Resource name of an NI arbitrary waveform generator.')
    parser.add_argument('-o', '--offset', default=0.0, type=float, help='DC offset (V)')
    parser.add_argument('-t', '--time', default=999999999999999, type=int, help='Generation time (s)')
    parser.add_argument('-op', '--option-string', default='', type=str, help='Option string')
    parser.add_argument('-sr', '--sample-rate', default=8000000, type=int, help='Samples per second')
    args = parser.parse_args(argsv)

    window = make_GUI(args)

    # main loop
    while True:
        action = None
        event = None
        values = None
        event, values = window.read()
        # print(event, values)
        action = update_GUI(window, event, values, args)
        if action == 'start':
            validate_all(window, event, values, args)
            event, values = window.read(timeout=0)
            mem_needed = int(values['samp_per_pulse']) + 3 * int(values['exp_scale'])
            process = Process(target=gen_pulse_train, args=(
            args.option_string, mem_needed, float(values['gain']), args.offset, args.time, values))
            process.start()
            all_threads.append(process)
        elif action == 'stop':
            for thread in all_threads:
                thread.terminate()


def main():
    _main(sys.argv[1:])


if __name__ == '__main__':
    freeze_support()
    main()