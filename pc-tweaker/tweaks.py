"""
Tweak definitions for PC Tweaker.

Each tweak is a dict. Kinds:
  "reg"    -> registry value. Fields: hive, key, val, vtype (REG_DWORD|REG_SZ),
              on (value to apply), off (value to restore, or DELETE to remove the value).
  "cmd"    -> reversible command. Fields: on (list of shell commands), off (list).
  "action" -> one-shot command (no revert). Fields: on (list of shell commands).

Every tweak also has: cat (category), name, desc, and an optional risk ("", "medium", "high").
Nothing here runs on import; this file is safe to load on any OS for inspection.
"""

DELETE = "__DELETE__"


def reg(cat, name, desc, hive, key, val, vtype, on, off, risk=""):
    return {"kind": "reg", "cat": cat, "name": name, "desc": desc, "risk": risk,
            "hive": hive, "key": key, "val": val, "vtype": vtype, "on": on, "off": off}


def cmd(cat, name, desc, on, off, risk=""):
    return {"kind": "cmd", "cat": cat, "name": name, "desc": desc, "risk": risk,
            "on": on, "off": off}


def action(cat, name, desc, on, risk=""):
    return {"kind": "action", "cat": cat, "name": name, "desc": desc, "risk": risk, "on": on}


HKCU = "HKCU"
HKLM = "HKLM"
DWORD = "REG_DWORD"
SZ = "REG_SZ"

TWEAKS = [
    # ---------------------------------------------------------------- PRIVACY
    reg("Privacy", "Disable telemetry", "Sets diagnostic data collection to the lowest level.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\DataCollection", "AllowTelemetry", DWORD, 0, DELETE),
    reg("Privacy", "Disable advertising ID", "Stops apps using your advertising ID for personalised ads.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\AdvertisingInfo", "Enabled", DWORD, 0, 1),
    reg("Privacy", "Disable tailored experiences", "Stops Windows tailoring tips/ads to your diagnostic data.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Privacy", "TailoredExperiencesWithDiagnosticDataEnabled", DWORD, 0, 1),
    reg("Privacy", "Disable activity feed", "Turns off the Windows Timeline activity feed.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\System", "EnableActivityFeed", DWORD, 0, DELETE),
    reg("Privacy", "Don't publish user activities", "Stops activity history being collected.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\System", "PublishUserActivities", DWORD, 0, DELETE),
    reg("Privacy", "Don't upload user activities", "Stops activity history syncing to the cloud.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\System", "UploadUserActivities", DWORD, 0, DELETE),
    reg("Privacy", "Disable location sensor", "Disables the Windows location service system-wide.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\LocationAndSensors", "DisableLocation", DWORD, 1, DELETE),
    reg("Privacy", "Disable Cortana", "Disables the Cortana assistant via policy.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\Windows Search", "AllowCortana", DWORD, 0, DELETE),
    reg("Privacy", "Disable Bing in Start search", "Removes web/Bing results from Start menu search.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Search", "BingSearchEnabled", DWORD, 0, 1),
    reg("Privacy", "Clear Cortana consent", "Clears the stored Cortana consent flag.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Search", "CortanaConsent", DWORD, 0, 1),
    reg("Privacy", "Disable feedback requests", "Stops Windows asking for feedback.",
        HKCU, r"SOFTWARE\Microsoft\Siuf\Rules", "NumberOfSIUFInPeriod", DWORD, 0, DELETE),
    reg("Privacy", "Disable Start suggestions", "Removes suggested apps from the Start menu.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "SubscribedContent-338388Enabled", DWORD, 0, 1),
    reg("Privacy", "Disable Settings suggestions", "Removes suggested content in the Settings app.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "SubscribedContent-338393Enabled", DWORD, 0, 1),
    reg("Privacy", "Disable Settings suggestions (2)", "Removes additional Settings suggestions.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "SubscribedContent-353694Enabled", DWORD, 0, 1),
    reg("Privacy", "Disable Settings suggestions (3)", "Removes additional Settings suggestions.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "SubscribedContent-353696Enabled", DWORD, 0, 1),
    reg("Privacy", "Disable lock screen tips", "Stops Windows Spotlight tips on the lock screen.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "SubscribedContent-338387Enabled", DWORD, 0, 1),
    reg("Privacy", "Disable soft landing tips", "Disables the 'tips & tricks' pop-ups.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "SoftLandingEnabled", DWORD, 0, 1),
    reg("Privacy", "Disable silent app installs", "Stops Windows silently installing promoted apps.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "SilentInstalledAppsEnabled", DWORD, 0, 1),
    reg("Privacy", "Disable pre-installed apps", "Stops suggested pre-installed apps from returning.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "PreInstalledAppsEnabled", DWORD, 0, 1),
    reg("Privacy", "Disable OEM pre-installed apps", "Stops OEM promoted apps.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "OemPreInstalledAppsEnabled", DWORD, 0, 1),
    reg("Privacy", "Disable welcome experience", "Disables the 'Windows welcome experience' screens.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "SubscribedContent-310093Enabled", DWORD, 0, 1),
    reg("Privacy", "Disable 'get even more out of Windows'", "Removes the post-update promo screen.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\UserProfileEngagement", "ScoobeSystemSettingEnabled", DWORD, 0, 1),
    reg("Privacy", "Disable tips notifications", "Stops Windows tip notifications.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\ContentDeliveryManager", "SubscribedContent-338389Enabled", DWORD, 0, 1),
    reg("Privacy", "Restrict inking text collection", "Stops Windows collecting your typed text for personalisation.",
        HKCU, r"SOFTWARE\Microsoft\Personalization\Settings", "RestrictImplicitTextCollection", DWORD, 1, 0),
    reg("Privacy", "Restrict inking ink collection", "Stops Windows collecting handwriting data.",
        HKCU, r"SOFTWARE\Microsoft\Personalization\Settings", "RestrictImplicitInkCollection", DWORD, 1, 0),
    reg("Privacy", "Disable typing personalisation", "Turns off the typing/inking personalisation store.",
        HKCU, r"SOFTWARE\Microsoft\Input\TIPC", "Enabled", DWORD, 0, 1),
    reg("Privacy", "Disable consumer features", "Stops auto-installed 'recommended' store apps.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\CloudContent", "DisableWindowsConsumerFeatures", DWORD, 1, DELETE),
    reg("Privacy", "Disable Windows Spotlight features", "Disables Spotlight-delivered content.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\CloudContent", "DisableWindowsSpotlightFeatures", DWORD, 1, DELETE),
    reg("Privacy", "Disable app-launch tracking", "Stops Windows tracking which apps you open.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "Start_TrackProgs", DWORD, 0, 1),
    reg("Privacy", "Disable Teams/Chat icon (Win11)", "Removes the built-in Teams Chat icon.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\Windows Chat", "ChatIcon", DWORD, 3, DELETE),

    # ------------------------------------------------------------ PERFORMANCE
    reg("Performance", "Visual effects: performance", "Sets visual effects to 'best performance'.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\VisualEffects", "VisualFXSetting", DWORD, 2, 0),
    reg("Performance", "Zero menu show delay", "Makes menus open instantly.",
        HKCU, r"Control Panel\Desktop", "MenuShowDelay", SZ, "0", "400"),
    reg("Performance", "Disable minimise/maximise animation", "Removes window min/max animation.",
        HKCU, r"Control Panel\Desktop\WindowMetrics", "MinAnimate", SZ, "0", "1"),
    reg("Performance", "Remove startup app delay", "Removes the artificial delay before startup apps launch.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Serialize", "StartupDelayInMSec", DWORD, 0, DELETE),
    reg("Performance", "Disable low disk space checks", "Stops the low-disk-space nag balloon.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer", "NoLowDiskSpaceChecks", DWORD, 1, DELETE),
    reg("Performance", "Auto-end hung tasks", "Automatically closes frozen apps on shutdown.",
        HKCU, r"Control Panel\Desktop", "AutoEndTasks", SZ, "1", "0"),
    reg("Performance", "Shorten hung-app timeout", "Reduces how long Windows waits on a frozen app.",
        HKCU, r"Control Panel\Desktop", "HungAppTimeout", SZ, "1000", "5000"),
    reg("Performance", "Shorten wait-to-kill app", "Reduces wait before force-closing apps at shutdown.",
        HKCU, r"Control Panel\Desktop", "WaitToKillAppTimeout", SZ, "2000", "20000"),
    reg("Performance", "Shorten wait-to-kill service", "Reduces wait before killing services at shutdown.",
        HKLM, r"SYSTEM\CurrentControlSet\Control", "WaitToKillServiceTimeout", SZ, "2000", "5000"),
    reg("Performance", "Prioritise foreground programs", "Tunes CPU scheduling toward the active app.",
        HKLM, r"SYSTEM\CurrentControlSet\Control\PriorityControl", "Win32PrioritySeparation", DWORD, 38, 2),
    reg("Performance", "Disable transparency", "Turns off taskbar/menu transparency effects.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize", "EnableTransparency", DWORD, 0, 1),
    reg("Performance", "Disable taskbar animations", "Removes taskbar animation effects.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "TaskbarAnimations", DWORD, 0, 1),
    reg("Performance", "Disable Aero shake", "Stops windows minimising when you shake the title bar.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "DisallowShaking", DWORD, 1, 0),
    reg("Performance", "Verbose shutdown/startup status", "Shows detailed status messages during boot.",
        HKLM, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System", "VerboseStatus", DWORD, 1, DELETE),
    reg("Performance", "Disable background apps", "Stops UWP apps running in the background.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\BackgroundAccessApplications", "GlobalUserDisabled", DWORD, 1, 0),
    reg("Performance", "Enable 'End Task' on taskbar (Win11)", "Adds 'End Task' to the taskbar right-click menu.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced\TaskbarDeveloperSettings", "TaskbarEndTask", DWORD, 1, 0),

    # --------------------------------------------------------------- SERVICES
    cmd("Services", "Disable SysMain (Superfetch)", "Can help on SSDs; stops aggressive preloading.",
        ['sc stop SysMain', 'sc config SysMain start= disabled'],
        ['sc config SysMain start= auto', 'sc start SysMain']),
    cmd("Services", "Disable DiagTrack telemetry service", "Stops the Connected User Experiences telemetry service.",
        ['sc stop DiagTrack', 'sc config DiagTrack start= disabled'],
        ['sc config DiagTrack start= auto', 'sc start DiagTrack']),
    cmd("Services", "Disable Windows Search index", "Disables search indexing (search still works, slower).",
        ['sc stop WSearch', 'sc config WSearch start= disabled'],
        ['sc config WSearch start= delayed-auto', 'sc start WSearch'], risk="medium"),
    cmd("Services", "Disable Print Spooler", "Disable only if you never print. Mitigates spooler exploits.",
        ['sc stop Spooler', 'sc config Spooler start= disabled'],
        ['sc config Spooler start= auto', 'sc start Spooler'], risk="medium"),
    cmd("Services", "Disable Fax service", "Disables the fax service.",
        ['sc stop Fax', 'sc config Fax start= disabled'], ['sc config Fax start= demand']),
    cmd("Services", "Disable Remote Registry", "Hardening: blocks remote registry editing.",
        ['sc stop RemoteRegistry', 'sc config RemoteRegistry start= disabled'],
        ['sc config RemoteRegistry start= demand']),
    cmd("Services", "Disable Xbox services", "Disables Xbox Live auth/save/networking services.",
        ['sc config XblAuthManager start= disabled', 'sc config XblGameSave start= disabled',
         'sc config XboxNetApiSvc start= disabled', 'sc config XboxGipSvc start= disabled'],
        ['sc config XblAuthManager start= demand', 'sc config XblGameSave start= demand',
         'sc config XboxNetApiSvc start= demand', 'sc config XboxGipSvc start= demand']),
    cmd("Services", "Disable Windows Error Reporting", "Stops error-report uploads.",
        ['sc stop WerSvc', 'sc config WerSvc start= disabled'], ['sc config WerSvc start= demand']),
    cmd("Services", "Disable Downloaded Maps Manager", "Disables offline maps background service.",
        ['sc stop MapsBroker', 'sc config MapsBroker start= disabled'],
        ['sc config MapsBroker start= delayed-auto', 'sc start MapsBroker']),
    cmd("Services", "Disable Retail Demo service", "Disables the in-store demo mode service.",
        ['sc stop RetailDemo', 'sc config RetailDemo start= disabled'], ['sc config RetailDemo start= demand']),
    cmd("Services", "Disable Windows Insider service", "Disables the Insider Program service.",
        ['sc stop wisvc', 'sc config wisvc start= disabled'], ['sc config wisvc start= demand']),
    cmd("Services", "Disable Program Compatibility Assistant", "Stops the compatibility-assistant pop-ups.",
        ['sc stop PcaSvc', 'sc config PcaSvc start= disabled'],
        ['sc config PcaSvc start= auto', 'sc start PcaSvc']),

    # ----------------------------------------------------------------- GAMING
    reg("Gaming", "Enable Game Mode", "Turns on Windows Game Mode.",
        HKCU, r"SOFTWARE\Microsoft\GameBar", "AutoGameModeEnabled", DWORD, 1, 0),
    reg("Gaming", "Disable Game DVR (user)", "Disables background game recording for the user.",
        HKCU, r"System\GameConfigStore", "GameDVR_Enabled", DWORD, 0, 1),
    reg("Gaming", "Disable Game DVR (policy)", "Disables Game DVR system-wide via policy.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\GameDVR", "AllowGameDVR", DWORD, 0, DELETE),
    reg("Gaming", "Hardware-accelerated GPU scheduling", "Enables HAGS (needs reboot + supported GPU).",
        HKLM, r"SYSTEM\CurrentControlSet\Control\GraphicsDrivers", "HwSchMode", DWORD, 2, 1),
    reg("Gaming", "Max system responsiveness", "Frees multimedia-reserved CPU for games.",
        HKLM, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile", "SystemResponsiveness", DWORD, 0, 20),
    reg("Gaming", "Disable network throttling", "Removes the network throttling index (good for gaming).",
        HKLM, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile", "NetworkThrottlingIndex", DWORD, 4294967295, 10),
    reg("Gaming", "Games task: GPU priority high", "Raises GPU priority for games.",
        HKLM, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games", "GPU Priority", DWORD, 8, 2),
    reg("Gaming", "Games task: CPU priority high", "Raises CPU priority for games.",
        HKLM, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games", "Priority", DWORD, 6, 2),
    reg("Gaming", "Games task: scheduling High", "Sets the games scheduling category to High.",
        HKLM, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games", "Scheduling Category", SZ, "High", "Medium"),
    reg("Gaming", "Games task: SFIO priority High", "Raises storage I/O priority for games.",
        HKLM, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Multimedia\SystemProfile\Tasks\Games", "SFIO Priority", SZ, "High", "Normal"),
    reg("Gaming", "Disable mouse acceleration", "Turns off 'enhance pointer precision'.",
        HKCU, r"Control Panel\Mouse", "MouseSpeed", SZ, "0", "1"),

    # -------------------------------------------------------------- UI / EXPLORER
    reg("Interface", "Show file extensions", "Always show file name extensions.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "HideFileExt", DWORD, 0, 1),
    reg("Interface", "Show hidden files", "Shows hidden files and folders.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "Hidden", DWORD, 1, 2),
    reg("Interface", "Open Explorer to This PC", "Makes File Explorer open to 'This PC'.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "LaunchTo", DWORD, 1, 2),
    reg("Interface", "Hide taskbar search box", "Hides the taskbar search box/field.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Search", "SearchboxTaskbarMode", DWORD, 0, 1),
    reg("Interface", "Hide Task View button", "Removes the Task View button from the taskbar.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "ShowTaskViewButton", DWORD, 0, 1),
    reg("Interface", "Left-align taskbar (Win11)", "Moves the taskbar icons to the left.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "TaskbarAl", DWORD, 0, 1),
    reg("Interface", "Hide Cortana button", "Removes the Cortana button from the taskbar.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "ShowCortanaButton", DWORD, 0, 1),
    reg("Interface", "Hide People button", "Removes the People button from the taskbar.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced\People", "PeopleBand", DWORD, 0, 1),
    reg("Interface", "Never combine taskbar buttons", "Shows labels and never groups taskbar buttons (Win10).",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "TaskbarGlomLevel", DWORD, 2, 0),
    reg("Interface", "Disable recent files in Quick Access", "Stops recent files appearing in Quick Access.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer", "ShowRecent", DWORD, 0, 1),
    reg("Interface", "Disable frequent folders", "Stops frequent folders in Quick Access.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer", "ShowFrequent", DWORD, 0, 1),
    reg("Interface", "Nav pane: expand to current folder", "Auto-expands the folder tree to your location.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "NavPaneExpandToCurrentFolder", DWORD, 1, 0),
    reg("Interface", "Disable snap assist flyout", "Stops the snap-assist suggestions popping up.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "EnableSnapAssistFlyout", DWORD, 0, 1),
    reg("Interface", "Dark mode (apps)", "Enables dark mode for apps.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize", "AppsUseLightTheme", DWORD, 0, 1),
    reg("Interface", "Dark mode (system)", "Enables dark mode for the system/taskbar.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Themes\Personalize", "SystemUsesLightTheme", DWORD, 0, 1),
    reg("Interface", "Show seconds in taskbar clock", "Adds seconds to the system clock.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\Advanced", "ShowSecondsInSystemClock", DWORD, 1, 0),
    reg("Interface", "Show full path in title bar", "Shows the full folder path in Explorer's title.",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Explorer\CabinetState", "FullPath", DWORD, 1, 0),
    reg("Interface", "Disable lock screen", "Skips the lock screen and goes straight to sign-in.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\Personalization", "NoLockScreen", DWORD, 1, DELETE),
    reg("Interface", "Disable Widgets (Win11)", "Disables the Widgets board.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Dsh", "AllowNewsAndInterests", DWORD, 0, 1),
    reg("Interface", "Disable News & Interests (Win10)", "Disables the taskbar news/weather feed.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\Windows Feeds", "EnableFeeds", DWORD, 0, DELETE),
    cmd("Interface", "Classic right-click menu (Win11)", "Restores the full Windows 10 context menu.",
        [r'reg add "HKCU\Software\Classes\CLSID\{86ca1aa0-34aa-4e8b-a509-50c905bae2a2}\InprocServer32" /f /ve'],
        [r'reg delete "HKCU\Software\Classes\CLSID\{86ca1aa0-34aa-4e8b-a509-50c905bae2a2}" /f']),

    # ---------------------------------------------------------------- SECURITY
    reg("Security", "Disable AutoRun/AutoPlay", "Blocks autorun on all drive types (malware mitigation).",
        HKCU, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\Explorer", "NoDriveTypeAutoRun", DWORD, 255, DELETE),
    reg("Security", "Raise UAC prompt level", "Always prompt on consent (more secure).",
        HKLM, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System", "ConsentPromptBehaviorAdmin", DWORD, 2, 5),
    reg("Security", "Disable Remote Assistance", "Blocks inbound Remote Assistance sessions.",
        HKLM, r"SYSTEM\CurrentControlSet\Control\Remote Assistance", "fAllowToGetHelp", DWORD, 0, 1),
    reg("Security", "Disable LLMNR", "Hardening: disables Link-Local Multicast Name Resolution.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows NT\DNSClient", "EnableMulticast", DWORD, 0, DELETE),
    reg("Security", "Clear pagefile at shutdown", "Wipes the pagefile on shutdown (slower shutdown).",
        HKLM, r"SYSTEM\CurrentControlSet\Control\Session Manager\Memory Management", "ClearPageFileAtShutdown", DWORD, 1, 0, risk="medium"),
    reg("Security", "Disable SmartScreen (Explorer)", "Turns off SmartScreen app/file checks. Reduces protection.",
        HKLM, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Policies\System", "EnableSmartScreen", DWORD, 0, 1, risk="high"),
    action("Security", "Enable Controlled Folder Access", "Ransomware protection via Defender (can block some apps).",
        ['powershell -NoProfile -Command "Set-MpPreference -EnableControlledFolderAccess Enabled"'], risk="medium"),
    action("Security", "Disable SMBv1", "Removes the legacy, insecure SMBv1 protocol.",
        ['powershell -NoProfile -Command "Disable-WindowsOptionalFeature -Online -FeatureName SMB1Protocol -NoRestart"'], risk="medium"),

    # ----------------------------------------------------------------- NETWORK
    reg("Network", "Disable Update delivery (P2P)", "Stops sharing Windows updates to other PCs.",
        HKLM, r"SOFTWARE\Policies\Microsoft\Windows\DeliveryOptimization", "DODownloadMode", DWORD, 0, DELETE),
    reg("Network", "Increase max user ports", "Raises the ephemeral port ceiling.",
        HKLM, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters", "MaxUserPort", DWORD, 65534, DELETE),
    reg("Network", "Lower TIME_WAIT delay", "Reuses closed TCP ports faster.",
        HKLM, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters", "TcpTimedWaitDelay", DWORD, 30, DELETE),
    reg("Network", "Set default TTL to 64", "Sets a standard IP time-to-live.",
        HKLM, r"SYSTEM\CurrentControlSet\Services\Tcpip\Parameters", "DefaultTTL", DWORD, 64, DELETE),
    cmd("Network", "TCP auto-tuning: disabled", "Can help on some flaky connections.",
        ['netsh int tcp set global autotuninglevel=disabled'],
        ['netsh int tcp set global autotuninglevel=normal'], risk="medium"),
    cmd("Network", "Use Cloudflare DNS (1.1.1.1)", "Sets DNS on the active adapter to Cloudflare.",
        ['netsh interface ip set dns name="Ethernet" static 1.1.1.1 primary',
         'netsh interface ip add dns name="Ethernet" 1.0.0.1 index=2'],
        ['netsh interface ip set dns name="Ethernet" dhcp'], risk="medium"),
    action("Network", "Flush DNS cache", "Clears the DNS resolver cache now.",
        ['ipconfig /flushdns']),
    action("Network", "Reset Winsock", "Resets the Winsock catalog (fixes some connection issues; reboot after).",
        ['netsh winsock reset'], risk="medium"),

    # ------------------------------------------------------------------- POWER
    action("Power", "Activate High Performance plan", "Switches to the High Performance power plan.",
        ['powercfg -setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c']),
    action("Power", "Add Ultimate Performance plan", "Creates and activates the hidden Ultimate plan.",
        ['powercfg -duplicatescheme e9a42b02-d5df-448d-aa00-03f14749eb61',
         'powercfg -setactive e9a42b02-d5df-448d-aa00-03f14749eb61']),
    cmd("Power", "Disable hibernation", "Turns off hibernation and removes hiberfil.sys.",
        ['powercfg -h off'], ['powercfg -h on']),
    reg("Power", "Disable Fast Startup", "Disables hybrid shutdown (fixes some boot/dual-boot issues).",
        HKLM, r"SYSTEM\CurrentControlSet\Control\Session Manager\Power", "HiberbootEnabled", DWORD, 0, 1),
    cmd("Power", "Never sleep (plugged in)", "Disables sleep on AC power.",
        ['powercfg -change standby-timeout-ac 0'], ['powercfg -change standby-timeout-ac 30']),
    cmd("Power", "Disable USB selective suspend", "Stops Windows power-cycling USB devices (AC).",
        ['powercfg -setacvalueindex scheme_current 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0',
         'powercfg -setactive scheme_current'],
        ['powercfg -setacvalueindex scheme_current 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 1',
         'powercfg -setactive scheme_current']),

    # ---------------------------------------------------------------- CLEANUP
    action("Cleanup", "Clear temp files", "Deletes files in your %TEMP% folder.",
        ['cmd /c del /q /f /s "%TEMP%\\*" 2>nul']),
    action("Cleanup", "Clear Windows temp", "Deletes files in C:\\Windows\\Temp.",
        ['cmd /c del /q /f /s "C:\\Windows\\Temp\\*" 2>nul']),
    action("Cleanup", "Empty Recycle Bin", "Empties the Recycle Bin for all drives.",
        ['powershell -NoProfile -Command "Clear-RecycleBin -Force -ErrorAction SilentlyContinue"']),
    action("Cleanup", "Clear Windows Update cache", "Stops update services and clears the download cache.",
        ['net stop wuauserv', 'net stop bits',
         'cmd /c rd /s /q "%WINDIR%\\SoftwareDistribution\\Download" 2>nul',
         'net start wuauserv', 'net start bits']),
    action("Cleanup", "Clear thumbnail cache", "Rebuilds Explorer's thumbnail cache.",
        ['cmd /c del /q /f /s "%LOCALAPPDATA%\\Microsoft\\Windows\\Explorer\\thumbcache_*.db" 2>nul']),
    action("Cleanup", "Run Disk Cleanup", "Opens the built-in Disk Cleanup tool.",
        ['cleanmgr /d C:']),
    action("Cleanup", "DISM component cleanup", "Reclaims space from the component store (slow).",
        ['dism /online /cleanup-image /startcomponentcleanup'], risk="medium"),
    action("Cleanup", "SFC system file check", "Scans and repairs protected system files.",
        ['sfc /scannow'], risk="medium"),
]


def categories():
    out = []
    for t in TWEAKS:
        if t["cat"] not in out:
            out.append(t["cat"])
    return out


if __name__ == "__main__":
    import sys
    if "--list" in sys.argv:
        for i, t in enumerate(TWEAKS, 1):
            r = f" [{t['risk']}]" if t["risk"] else ""
            print(f"{i:3}. [{t['cat']:<11}] {t['name']}{r}")
    print(f"\nTotal tweaks: {len(TWEAKS)} across {len(categories())} categories: {', '.join(categories())}")
