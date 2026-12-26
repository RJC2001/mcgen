; Inno Setup script for mcgen.
; Build with packaging\build.ps1; the application is expected in build\out.

#define AppName "mcgen"
#define AppPublisher "mcgen contributors"
#define AppUrl "https://github.com/RJC2001/mcgen"

[Setup]
AppId={{C42C2CF1-9B64-4CAF-9C24-CAF3774B03D8}
AppName={#AppName}
AppVerName={#AppName}
AppPublisher={#AppPublisher}
AppPublisherURL={#AppUrl}
AppSupportURL={#AppUrl}
AppUpdatesURL={#AppUrl}
DefaultDirName={localappdata}\Programs\mcgen
DefaultGroupName=mcgen
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=..\build\out
OutputBaseFilename=mcgen-setup
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\mcgen.exe
UninstallDisplayName={#AppName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
LicenseFile=..\LICENSE

[Languages]
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\build\out\mcgen.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion isreadme
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\mcgen"; Filename: "{app}\mcgen.exe"
Name: "{group}\{cm:UninstallProgram,mcgen}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\mcgen"; Filename: "{app}\mcgen.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\mcgen.exe"; Description: "{cm:LaunchProgram,mcgen}"; Flags: nowait postinstall skipifsilent
