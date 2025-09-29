[Setup]
AppName=Transport System
AppVersion=1.0
DefaultDirName={pf}\Transport System
DefaultGroupName=Transport System
OutputDir=dist
OutputBaseFilename=transport_system_setup
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\main_window.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "logo.png"; DestDir: "{app}"; Flags: ignoreversion
Source: "db\*"; DestDir: "{app}\db"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "ui\*"; DestDir: "{app}\ui"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "utils\*"; DestDir: "{app}\utils"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "tickets\*"; DestDir: "{app}\tickets"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Transport System"; Filename: "{app}\main_window.exe"
Name: "{group}\Désinstaller Transport System"; Filename: "{uninstallexe}"

[Run]
Filename: "{app}\main_window.exe"; Description: "Lancer Transport System"; Flags: nowait postinstall skipifsilent
