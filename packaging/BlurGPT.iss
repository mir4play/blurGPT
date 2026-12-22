; BlurGPT Windows installer (Inno Setup)
; Starter script for #121 — conventional BlurGPT-Setup.exe
;
; Prerequisites:
;   - PyInstaller onedir build produced by: pyinstaller blurGPT.spec
;   - Output expected at: ..\dist\BlurGPT\
;   - Optional: models\blurGPT.pt and ffmpeg\ffmpeg.exe already bundled by the spec
;     (or place them under dist/BlurGPT before compiling the installer)
;   - Optional: packaging\licenses\ containing full third-party license texts
;
; Build (on Windows with Inno Setup installed):
;   iscc packaging\BlurGPT.iss
;
; The installer:
;   - Places the application under {autopf}\BlurGPT (Program Files)
;   - Sets BLURGPT_USER_DATA=1 so writable dirs go to %APPDATA%\BlurGPT
;   - Creates a Start Menu shortcut
;   - Displays a short license summary (LicenseFile)
;   - Copies packaging\licenses\ to {app}\licenses\ when the directory exists
;   - Does NOT delete user data on uninstall
;
; Full third-party license texts still need to be collected and bundled
; before a public release. See docs/THIRD_PARTY_LICENSES.md and packaging/LICENSE.txt.

#define MyAppName "BlurGPT"
#define MyAppVersion "0.6.0"
#define MyAppPublisher "mir4play"
#define MyAppURL "https://github.com/mir4play/blurGPT"
#define MyAppExeName "BlurGPT.exe"

[Setup]
AppId={{8F4E2A1C-9B3D-4E7F-A2C5-1D6E8F0A3B7C}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
OutputDir=Output
OutputBaseFilename=BlurGPT-Setup
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
LicenseFile=LICENSE.txt

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
; Bundle the entire PyInstaller onedir output
Source: "..\dist\BlurGPT\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; Include the short license summary next to the executable for reference
Source: "LICENSE.txt"; DestDir: "{app}"; Flags: ignoreversion
; Include full third-party license texts when the licenses/ directory is populated
Source: "licenses\*"; DestDir: "{app}\licenses"; Flags: ignoreversion recursesubdirs createallsubdirs skipifsourcedoesntexist

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Parameters: ""
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
; Ensure per-user writable data root is used (non-writable Program Files install)
Root: HKCU; Subkey: "Environment"; ValueType: string; ValueName: "BLURGPT_USER_DATA"; ValueData: "1"; Flags: uninsdeletevalue

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Intentionally empty: do not remove user videos, outputs, settings, or logs
; under %APPDATA%\BlurGPT. Users must delete that folder manually if desired.

[Code]
function InitializeSetup(): Boolean;
begin
  Result := True;
end;
