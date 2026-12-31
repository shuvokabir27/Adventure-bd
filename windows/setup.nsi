Unicode true
!include MUI2.nsh
Name "Adventure BD"
OutFile "Adventure_BD_Setup.exe"
InstallDir "$LOCALAPPDATA\Programs\Adventure BD"
RequestExecutionLevel user
SetCompressor /SOLID /FINAL lzma
SetCompressorDictSize 64
!define MUI_ICON "icon.ico"
!define MUI_UNICON "icon.ico"
!define MUI_FINISHPAGE_RUN "$INSTDIR\Adventure BD.exe"
VIProductVersion "3.61.0.0"
VIAddVersionKey "ProductName" "Adventure BD"
VIAddVersionKey "CompanyName" "Baluka Soft"
VIAddVersionKey "FileDescription" "Adventure BD Setup"
VIAddVersionKey "FileVersion" "3.61"
VIAddVersionKey "LegalCopyright" "Baluka Soft"
!insertmacro MUI_PAGE_DIRECTORY
!insertmacro MUI_PAGE_INSTFILES
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "English"
!define UK "Software\Microsoft\Windows\CurrentVersion\Uninstall\AdventureBD"
Section
  nsExec::Exec 'taskkill /IM "Adventure BD.exe"'
  Pop $0
  Sleep 600
  SetOutPath "$INSTDIR"
  RMDir /r "$INSTDIR\resources\app"
  File /r "win\*.*"
  WriteUninstaller "$INSTDIR\Uninstall.exe"
  CreateShortcut "$DESKTOP\Adventure BD.lnk" "$INSTDIR\Adventure BD.exe"
  CreateShortcut "$SMPROGRAMS\Adventure BD.lnk" "$INSTDIR\Adventure BD.exe"
  WriteRegStr HKCU "${UK}" "DisplayName" "Adventure BD"
  WriteRegStr HKCU "${UK}" "DisplayVersion" "3.61"
  WriteRegStr HKCU "${UK}" "Publisher" "Baluka Soft"
  WriteRegStr HKCU "${UK}" "DisplayIcon" "$INSTDIR\Adventure BD.exe"
  WriteRegStr HKCU "${UK}" "UninstallString" '"$INSTDIR\Uninstall.exe"'
SectionEnd
Section "Uninstall"
  Delete "$DESKTOP\Adventure BD.lnk"
  Delete "$SMPROGRAMS\Adventure BD.lnk"
  Delete "$INSTDIR\Adventure BD.exe"
  Delete "$INSTDIR\*.dll"
  Delete "$INSTDIR\*.pak"
  Delete "$INSTDIR\*.bin"
  Delete "$INSTDIR\*.dat"
  Delete "$INSTDIR\*.json"
  Delete "$INSTDIR\LICENSE*"
  Delete "$INSTDIR\version"
  RMDir /r "$INSTDIR\resources"
  RMDir /r "$INSTDIR\locales"
  Delete "$INSTDIR\Uninstall.exe"
  RMDir "$INSTDIR"
  DeleteRegKey HKCU "${UK}"
SectionEnd
