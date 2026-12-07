Unicode true
Name "Booth Mitra Parchi"
OutFile "..\dist\Booth-Mitra-Parchi-Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Booth Mitra Parchi"
InstallDirRegKey HKCU "Software\Booth Mitra Parchi" "InstallDir"
RequestExecutionLevel user
SetCompressor /SOLID lzma
ShowInstDetails show
ShowUninstDetails show

!include "MUI2.nsh"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"

!define UninstallKey "Software\Microsoft\Windows\CurrentVersion\Uninstall\BoothMitraParchi"

Section "Install"
    SetShellVarContext current
    SetOutPath "$INSTDIR"
    File /oname=Booth-Mitra-Parchi.exe "..\dist\Booth-Mitra-Parchi-Portable.exe"
    WriteUninstaller "$INSTDIR\Uninstall.exe"
    CreateDirectory "$SMPROGRAMS\Booth Mitra Parchi"
    CreateShortcut "$SMPROGRAMS\Booth Mitra Parchi\Booth Mitra Parchi.lnk" "$INSTDIR\Booth-Mitra-Parchi.exe"
    WriteRegStr HKCU "Software\Booth Mitra Parchi" "InstallDir" "$INSTDIR"
    WriteRegStr HKCU "${UninstallKey}" "DisplayName" "Booth Mitra Parchi"
    WriteRegStr HKCU "${UninstallKey}" "DisplayIcon" "$INSTDIR\Booth-Mitra-Parchi.exe"
    WriteRegStr HKCU "${UninstallKey}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
    WriteRegDWORD HKCU "${UninstallKey}" "NoModify" 1
    WriteRegDWORD HKCU "${UninstallKey}" "NoRepair" 1
SectionEnd

Section "Uninstall"
    SetShellVarContext current
    Delete "$SMPROGRAMS\Booth Mitra Parchi\Booth Mitra Parchi.lnk"
    RMDir "$SMPROGRAMS\Booth Mitra Parchi"
    Delete "$INSTDIR\Booth-Mitra-Parchi.exe"
    Delete "$INSTDIR\Uninstall.exe"
    RMDir "$INSTDIR"
    DeleteRegKey HKCU "${UninstallKey}"
    DeleteRegKey HKCU "Software\Booth Mitra Parchi"
SectionEnd
