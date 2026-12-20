[Setup]
AppName=NaN Dictation
AppVersion=0.1.0
DefaultDirName={localappdata}\Programs\NaN Dictation
PrivilegesRequired=lowest
OutputDir=dist
OutputBaseFilename=NaN-Dictation-Setup
UninstallDisplayIcon={app}\NaN-Dictation.exe
Compression=lzma2
[Files]
Source: "dist\NaN-Dictation.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "LICENSE"; DestDir: "{app}"
[Icons]
Name: "{userprograms}\NaN Dictation"; Filename: "{app}\NaN-Dictation.exe"
