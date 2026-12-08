; Inno Setup Skript für Rocket League Live Dashboard (Mehrsprachig)

#define MyAppName "Rocket League Live Dashboard"
#define MyAppVersion "1.0.0"
#define MyAppPublisher "phlnet"
#define MyAppURL "https://rl-dashboard.phlnet.de"
#define MyAppExeName "RL_Live_Dashboard.exe"

[Setup]
AppId={{8D6F72C4-31E8-4B8F-9C21-RLDASHBOARD01}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
DefaultDirName={localappdata}\Programs\RL_Live_Dashboard
DefaultGroupName={#MyAppName}
PrivilegesRequired=lowest
OutputDir=dist_installer
OutputBaseFilename=RL_Live_Dashboard_Setup
SetupIconFile=assets\app.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern dark
WizardImageFile=assets\wizard_banner.bmp
WizardSmallImageFile=assets\wizard_small.bmp
WizardImageStretch=yes
ShowLanguageDialog=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"
Name: "german"; MessagesFile: "compiler:Languages\German.isl"
Name: "french"; MessagesFile: "compiler:Languages\French.isl"
Name: "spanish"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "italian"; MessagesFile: "compiler:Languages\Italian.isl"
Name: "portuguese"; MessagesFile: "compiler:Languages\Portuguese.isl"
Name: "brazilianportuguese"; MessagesFile: "compiler:Languages\BrazilianPortuguese.isl"
Name: "dutch"; MessagesFile: "compiler:Languages\Dutch.isl"
Name: "polish"; MessagesFile: "compiler:Languages\Polish.isl"
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"
Name: "russian"; MessagesFile: "compiler:Languages\Russian.isl"
Name: "japanese"; MessagesFile: "compiler:Languages\Japanese.isl"
Name: "korean"; MessagesFile: "compiler:Languages\Korean.isl"

[CustomMessages]
english.AutostartDesc=Start automatically with Windows
english.OptionsGroup=Options:
english.UninstallName=Uninstall
english.LaunchNow=Launch {#MyAppName} now

german.AutostartDesc=Automatisch mit Windows starten
german.OptionsGroup=Optionen:
german.UninstallName=Deinstallieren
german.LaunchNow={#MyAppName} jetzt starten

french.AutostartDesc=Démarrer automatiquement avec Windows
french.OptionsGroup=Options :
french.UninstallName=Désinstaller
french.LaunchNow=Lancer {#MyAppName} maintenant

spanish.AutostartDesc=Iniciar automáticamente con Windows
spanish.OptionsGroup=Opciones:
spanish.UninstallName=Desinstalar
spanish.LaunchNow=Iniciar {#MyAppName} ahora

italian.AutostartDesc=Avvia automaticamente con Windows
italian.OptionsGroup=Opzioni:
italian.UninstallName=Disinstalla
italian.LaunchNow=Avvia {#MyAppName} ora

dutch.AutostartDesc=Automatisch starten met Windows
dutch.OptionsGroup=Opties:
dutch.UninstallName=Verwijderen
dutch.LaunchNow={#MyAppName} nu starten

polish.AutostartDesc=Uruchom automatycznie z systemem Windows
polish.OptionsGroup=Opcje:
polish.UninstallName=Odinstaluj
polish.LaunchNow=Uruchom {#MyAppName} teraz

portuguese.AutostartDesc=Iniciar automaticamente com o Windows
portuguese.OptionsGroup=Opções:
portuguese.UninstallName=Desinstalar
portuguese.LaunchNow=Iniciar {#MyAppName} agora

brazilianportuguese.AutostartDesc=Iniciar automaticamente com o Windows
brazilianportuguese.OptionsGroup=Opções:
brazilianportuguese.UninstallName=Desinstalar
brazilianportuguese.LaunchNow=Iniciar {#MyAppName} agora

turkish.AutostartDesc=Windows ile otomatik başlat
turkish.OptionsGroup=Seçenekler:
turkish.UninstallName=Kaldır
turkish.LaunchNow={#MyAppName} uygulamasını şimdi başlat

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"
Name: "autostart"; Description: "{cm:AutostartDesc}"; GroupDescription: "{cm:OptionsGroup}"; Flags: unchecked

[Files]
Source: "dist\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\{cm:UninstallName}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon

[Registry]
Root: HKCU; Subkey: "Software\Microsoft\Windows\CurrentVersion\Run"; ValueType: string; ValueName: "RL_Live_Dashboard"; ValueData: """{app}\{#MyAppExeName}"""; Flags: uninsdeletevalue; Tasks: autostart

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchNow}"; Flags: nowait postinstall skipifsilent
