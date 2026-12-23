import subprocess
import getpass

username = getpass.getuser()
config_path = r"C:\Versions\options\options.txt"  # Your main config.txt path
path = fr"C:\Users\{username}\AppData\Roaming\Minecraft Bedrock\Users" # Minecraft Bedrock Path
command = f'Get-ChildItem "{path}" -Directory | Select-Object -ExpandProperty Name'

def run_powershell(command):
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return result.stdout.strip().splitlines()

all_acc = run_powershell(command)

acc_mcpe_paths = []

for acc_ in all_acc:
    if acc_ == 'Shared':  # Skip the Shared Directory
        continue
    else:
        # Make the paths
        acc_mcpe_paths.append(f'{path}\\{acc_}\games\com.mojang\minecraftpe')

for acc_mcpe_path in acc_mcpe_paths:
    copy_cmd = f'Copy-Item -Path "{config_path}" -Destination "{acc_mcpe_path}" -Force'
    print('Adding options.txt to directory: ', acc_mcpe_path)
    run_powershell(copy_cmd)