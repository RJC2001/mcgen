; Inno Setup script for MCgen.
; Build with packaging\build.ps1; the application is expected in build\out.

#define AppName "MCgen"
#define AppPublisher "RJC"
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
DefaultGroupName=MCgen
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
ShowLanguageDialog=no
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
LicenseFile=..\LICENSE

; Nobody is asked: Windows says the language, and the first one is for all others.
[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\build\out\mcgen.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\README.md"; DestDir: "{app}"; Flags: ignoreversion isreadme
Source: "..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion

; the shortcuts were once called mcgen
[InstallDelete]
Type: files; Name: "{group}\mcgen.lnk"
Type: files; Name: "{autodesktop}\mcgen.lnk"; Tasks: desktopicon

[Icons]
Name: "{group}\MCgen"; Filename: "{app}\mcgen.exe"
Name: "{group}\{cm:UninstallProgram,MCgen}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\MCgen"; Filename: "{app}\mcgen.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\mcgen.exe"; Description: "{cm:LaunchProgram,MCgen}"; Flags: nowait postinstall skipifsilent
