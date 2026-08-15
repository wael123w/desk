[Setup]
AppId={{E58F72D1-B73C-4315-998C-8BE743E5104A}
AppName=AI Desktop Studio
AppVersion=1.0.0
AppVerName=AI Desktop Studio 1.0.0
AppPublisher=AI Desktop Studio Technologies Ltd.
AppPublisherURL=https://codecanyon.net
AppSupportURL=https://codecanyon.net
AppUpdatesURL=https://codecanyon.net
DefaultDirName={autopf}\AI Desktop Studio
DefaultGroupName=AI Desktop Studio
AllowNoIcons=yes
LicenseFile=..\LICENSE
OutputDir=..\dist
OutputBaseFilename=AI Desktop Studio Setup
SetupIconFile=..\assets\icon.ico
Compression=lzma2/ultra64
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\AI Desktop Studio.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\assets\*"; DestDir: "{app}\assets"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\AI Desktop Studio"; Filename: "{app}\AI Desktop Studio.exe"; IconFilename: "{app}\assets\icon.ico"
Name: "{group}\{cm:UninstallProgram,AI Desktop Studio}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\AI Desktop Studio"; Filename: "{app}\AI Desktop Studio.exe"; IconFilename: "{app}\assets\icon.ico"; Tasks: desktopicon

[Run]
Filename: "{app}\AI Desktop Studio.exe"; Description: "{cm:LaunchProgram,AI Desktop Studio}"; Flags: nowait postinstall skipifsilent
