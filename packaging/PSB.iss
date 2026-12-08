[Setup]
AppId=Swotboysandy.PSB
AppName=Portable Status Bar
AppVersion=0.1.0
DefaultDirName={localappdata}\Programs\PSB
DefaultGroupName=Portable Status Bar
PrivilegesRequired=lowest
OutputDir=..\dist
OutputBaseFilename=PSB-Setup
UninstallDisplayIcon={app}\PSB.exe
CloseApplications=yes
WizardStyle=modern

[Files]
Source: "..\dist\PSB.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\Portable Status Bar"; Filename: "{app}\PSB.exe"

[Run]
Filename: "{app}\PSB.exe"; Description: "Launch Portable Status Bar"; Flags: nowait postinstall skipifsilent
