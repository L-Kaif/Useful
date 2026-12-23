import subprocess

path_to_msixvc = r"C:\Versions\1.26.70.msixvc"
path_to_org_GLH = r"C:\XboxGames\Minecraft for Windows\Content\gamelaunchhelper.exe"

source_GLH = r"D:\exclusions\gamelaunchhelper.exe"
destination_GLH = r"C:\XboxGames\Minecraft for Windows\Content"

source_mods = r"C:\Versions\mods\KG-UP-GOAT.dll"
destination_mods = r"C:\Users\Owner\AppData\Roaming\Minecraft Bedrock\mods"

source_vcruntime_140_1 = r"C:\Versions\mods\vcruntime140_1.dll"
destination_vcruntime_140_1 = r"C:\XboxGames\Minecraft for Windows\Content"

command_to_register = r'''
$exe = "C:\XboxGames\Minecraft For Windows\Minecraft.Windows.exe"

$types = @{
    ".mcaddon"     = "Minecraft.Addon"
    ".mcpack"      = "Minecraft.Pack"
    ".mcworld"     = "Minecraft.World"
    ".mctemplate"  = "Minecraft.Template"
    ".mcstructure" = "Minecraft.Structure"
}

foreach ($ext in $types.Keys) {
    $progId = $types[$ext]
    $extKey = "HKCU:\Software\Classes\$ext"
    $progKey = "HKCU:\Software\Classes\$progId"

    New-Item -Path $extKey -Force | Out-Null
    Set-Item -Path $extKey -Value $progId

    New-Item -Path "$progKey\DefaultIcon" -Force | Out-Null
    Set-Item -Path "$progKey\DefaultIcon" -Value "`"$exe`",0"

    New-Item -Path "$progKey\shell\open\command" -Force | Out-Null
    Set-Item -Path "$progKey\shell\open\command" -Value "`"$exe`" `"%1`""
}

Write-Output "Minecraft associations registered."
'''


def run_command(command: str):
    result = subprocess.run(
        ["powershell", "-NoProfile", "-Command", command],
        capture_output=True,
        text=True
    )

    if result.returncode != 0:
        print("PowerShell error:", result.stderr.strip())

    return result.stdout.strip()

PackageFullName = run_command(
    "Get-AppxPackage *Minecraft* | Select-Object -ExpandProperty PackageFullName"
)

# Remove AppxPackage
if PackageFullName:
	print(f'Removing {PackageFullName}')
	run_command(f"Remove-AppxPackage {PackageFullName}")



# Add App Package
print(f'Adding App Pacakge {path_to_msixvc}')
run_command(f"Add-AppPackage {path_to_msixvc}")

# Delete Original gamelaunchhelper.exe
print(f'Deleting the original gamelauchhelper.exe')
run_command(f'Remove-Item -Path "{path_to_org_GLH}" -Force')

# Copy onix gamelaunchhelper.exe and paste
print(f'Pasting the onix provided gamelauchhelper')
print(run_command(f'Copy-Item -Path "{source_GLH}" -Destination "{destination_GLH}" -Force'))

# Adding mods
print("Adding mods . BIG THANK YOU FOR KG UP GOAT FOR THE FILES.")
run_command(f'Copy-Item -Path "{source_mods}" -Destination "{destination_mods}" -Force')

# Adding vcruntime
print('Adding vcruntime')
run_command(f'Copy-Item -Path "{source_vcruntime_140_1}" -Destination "{destination_vcruntime_140_1}" -Force')

# Adding Registeries
print('Adding Registries')
run_command(command_to_register)