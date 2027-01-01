# Inno Setup installer script
; Requires Inno Setup 6

[Setup]
AppName=Booth Mitra Parchi
AppVersion=1.1.0
AppPublisher=Rohitaksh Tech & Media
AppPublisherURL=https://github.com/jkaryan046-eng/Booth-Mitra-Parchi
DefaultDirName={autopf}\Booth Mitra Parchi
DefaultGroupName=Booth Mitra Parchi
UninstallDisplayIcon={app}\BoothMitraParchi.exe
OutputDir=installer
OutputBaseFilename=BoothMitraParchi-Setup-1.1.0
SetupIconFile=assets\booth-mitra.ico
Compression=lzma
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible

[Files]
Source: "dist\BoothMitraParchi.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Booth Mitra Parchi"; Filename: "{app}\BoothMitraParchi.exe"
Name: "{autodesktop}\Booth Mitra Parchi"; Filename: "{app}\BoothMitraParchi.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; GroupDescription: "Additional tasks:"
