

from utils.TimestampPrint import timestamped_print
from tkinter import messagebox

def get_num_modules(config_path):
    mods = 0
    try:
        with open(config_path, 'r') as file:
            lines = iter(file.readlines())

            for i in range(10):
                sp = next(lines).split('=')
                if sp[0].strip() == 'number_of_channels':
                    mods = int(int(sp[1]) / 32)
                    print(mods)
                    return mods
                
    except (FileNotFoundError, IOError, Exception) as e:
        timestamped_print(f"There was an error modifying the firmware filepath in the configuration file: {e}")
        return 0

    return get_num_modules

if __name__ == "__main__":

    path = "C:\\Users\\xande\\Documents\\SALER-RESEARCH\\Configuration Files\\ffs2.ini"
    
    modules = get_num_modules(path)

    if modules < 1 or modules > 4:
        messagebox.showerror(title="Configuration Error", message=f"Number of Modules detected ({modules}) not in range 1-4. (If this is intentional you must modify this script)")
        exit(1)
    
    if not messagebox.askyesno(title="Notice", message=f"The number of modules in the configuration file is {modules}. Is this correct?"):
        messagebox.showerror(title="Configuration Error", message=f"Please correct your configuration file to include the correct number of modules")
        exit(1)
