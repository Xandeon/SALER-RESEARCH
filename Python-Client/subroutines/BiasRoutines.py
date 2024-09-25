

# assumes correct pipe setup

def single_channel_scan(pipes, channel, num_modules, **kwargs):

    # parse 
    if  num_modules < 1 or num_modules > 4:
        print("Number of modules: '{num_modules}' out of range 1-4")
        return
    
    if channel < 0 or channel > num_modules * 32:
        print(f"Channel: {channel} out of range 1-{num_modules*32}")

    # defaults
    settings = {"bias_scan_start_offset": -300, 
                "bias_scan_step_size": 1, 
                "bias_scan_steps": 600,
                "bias_scan_wait_time": 10}
    
    # parse kwargs
    for key, value in kwargs.items():
        if key in settings.keys():
            settings[key] = value
        else:
            print(f"supplied kwarg: '{key}' not use in 'single_channel_scan'. (Check for misspelling)")
            return
    
    # loop to disable channels
    for chan in range(num_modules * 32):

        if chan == channel: # skip over the channel
            continue 
        
        try:
            pipes.set_acquisition_value_task_command(chan, "bias_dac_enable", 0)
        except Exception as e:
            print(e)




    # loop to enable channels
    for chan in range(num_modules * 32):
        try:
            pipes.set_acquisition_value_task_command(chan, "bias_dac_enable", 1)
        except Exception as e:
            print(e)
    




    
    pass



