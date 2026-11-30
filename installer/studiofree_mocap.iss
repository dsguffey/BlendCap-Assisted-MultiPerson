; StudioFree MoCap per-user offline installer (Inno Setup 7.x).
; Distribute inside one ZIP beside its verified payload/ directory.
; The Python maintenance script uses the packaged offline control runtime.
; It never reads or removes project data.

#ifndef ProductVersion
  #error ProductVersion is required
#endif
#ifndef ExpectedPackageSHA256
  #error ExpectedPackageSHA256 is required
#endif
#if Len(ExpectedPackageSHA256) != 64
  #error ExpectedPackageSHA256 must be a SHA-256 hex digest
#endif
#if !defined(InternalValidation) && !defined(SignToolName)
  #error Customer installers require Authenticode signing
#endif
#if defined(TrustedInternalQa) && (!defined(InternalValidation) || !defined(SignToolName))
  #error Trusted internal QA requires internal validation and Authenticode signing
#endif
#define VerifierSHA256 GetSHA256OfFile("verify_sidecar.ps1")
#ifdef InternalValidation
  #ifdef TrustedInternalQa
    #define StudioFreeName "StudioFree MoCap INTERNAL QA ONLY"
  #else
    #define StudioFreeName "StudioFree MoCap INTERNAL TEST ONLY"
  #endif
  #define StudioFreeRoot "VTA-InternalTest"
#else
  #define StudioFreeName "StudioFree MoCap"
  #define StudioFreeRoot "VTA"
#endif
#define StudioFreeProgram "{localappdata}\Programs\" + StudioFreeRoot
#define StudioFreeData "{localappdata}\" + StudioFreeRoot
#define StudioFreeInstaller StudioFreeProgram + "\Installer"

[Setup]
#ifdef InternalValidation
AppId={{A83B7D2A-0AD5-4B37-A30B-57429D193E29}
#else
AppId={{D377EBD6-3302-4AC4-A49E-7F4247FE2321}
#endif
AppName={#StudioFreeName}
AppVersion={#ProductVersion}
AppPublisher=Arcomade
DefaultDirName={#StudioFreeInstaller}
DisableDirPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
#ifdef TrustedInternalQa
OutputBaseFilename=StudioFreeMoCap-{#ProductVersion}-INTERNAL-QA-ONLY
#elif defined(InternalValidation)
OutputBaseFilename=StudioFreeMoCap-{#ProductVersion}-INTERNAL-TEST
#elif defined(SignToolName)
OutputBaseFilename=StudioFreeMoCap-{#ProductVersion}
#else
OutputBaseFilename=StudioFreeMoCap-{#ProductVersion}-unsigned-test
#endif
Compression=lzma2
SolidCompression=yes
CloseApplications=no
RestartApplications=no
SetupLogging=yes
UninstallLogging=yes
UninstallDisplayName={#StudioFreeName}
UsePreviousAppDir=no
#ifdef SignToolName
SignTool={#SignToolName}
SignedUninstaller=yes
#endif

[Messages]
ConfirmUninstall=Remove %1 from this computer?%n%nYour Blender projects and licensing data will be kept.
UninstalledMost=%1 could not remove all application files.%n%nSee the uninstall log for details.

[Files]
Source: "verify_sidecar.ps1"; DestDir: "{app}"; Flags: ignoreversion noencryption
Source: "{src}\payload\*"; DestDir: "{app}\payload"; Flags: external recursesubdirs createallsubdirs ignoreversion

[InstallDelete]
; A full replacement must remove A-only files before copying payload B.
Type: filesandordirs; Name: "{app}\payload"

#ifndef InternalValidation
[Icons]
Name: "{userprograms}\StudioFree MoCap\Customer Documents"; Filename: "{app}\payload\Customer-Documents"
Name: "{userprograms}\StudioFree MoCap\Third-Party Notices and Source"; Filename: "{app}\payload\legal"
#endif

[Code]
var
  BlenderPage: TInputFileWizardPage;
  BlenderChoices: TNewComboBox;
  BlenderSupportNotice: TNewStaticText;
  CopyStarted: Int64;
  CopyTimingActive: Boolean;

function GetTickCount64(): Int64;
  external 'GetTickCount64@kernel32.dll stdcall';

function StartStage(const Stage: String): Int64;
begin
  Log('StudioFree timing stage=' + Stage + ' state=started');
  Result := GetTickCount64();
end;

procedure FinishStage(const Stage: String; Started: Int64; Succeeded: Boolean);
var
  State: String;
begin
  if Succeeded then State := 'succeeded' else State := 'failed';
  Log(Format('StudioFree timing stage=%s state=%s elapsed_ms=%d', [Stage, State, GetTickCount64() - Started]));
end;

procedure SetInstallStatus(const Caption: String);
begin
  WizardForm.StatusLabel.Caption := Caption;
  WizardForm.StatusLabel.Update;
end;

procedure SetUninstallStatus(const Caption: String);
begin
  UninstallProgressForm.StatusLabel.Caption := Caption;
  UninstallProgressForm.StatusLabel.Update;
end;

function SupportedBlender(Major, Minor: Word): Boolean;
begin
  Result := (Major = 5) and ((Minor = 2) or (Minor = 3));
end;

function ExperimentalBlender(Major, Minor: Word): Boolean;
begin
  Result := (Major = 5) and (Minor < 2);
end;

function PermittedBlender(Major: Word): Boolean;
begin
  Result := Major >= 5;
end;

procedure AddBlenderCandidate(const FileName: String);
var
  Exe: String;
  Major, Minor, Revision, Build: Word;
begin
  Exe := RemoveQuotes(Trim(FileName));
  { Registry discovery should only examine absolute local drive paths. }
  if (Length(Exe) < 3) or (Copy(Exe, 2, 2) <> ':\') then Exit;
  Exe := ExpandFileName(Exe);
  if not SameText(ExtractFileName(Exe), 'blender.exe') or (BlenderChoices.Items.IndexOf(Exe) >= 0) then Exit;
  if GetVersionComponents(Exe, Major, Minor, Revision, Build) and
      PermittedBlender(Major) then
    BlenderChoices.Items.Add(Exe);
end;

procedure DiscoverStandardBlender(const Series: String);
begin
  AddBlenderCandidate(ExpandConstant('{commonpf64}\Blender Foundation\Blender ' + Series + '\blender.exe'));
  AddBlenderCandidate(ExpandConstant('{userpf}\Blender Foundation\Blender ' + Series + '\blender.exe'));
end;

procedure DiscoverBlenderInRegistry(Root: Integer);
var
  Entries: TArrayOfString;
  InstallLocation, DisplayName, Exe, Subkey, ProgId, OpenCommand: String;
  I, ClosingQuote: Integer;
begin
  if RegQueryStringValue(Root, 'Software\Microsoft\Windows\CurrentVersion\App Paths\blender.exe', '', Exe) then
    AddBlenderCandidate(Exe);
  if RegQueryStringValue(Root, 'Software\Classes\.blend', '', ProgId) and (ProgId <> '') and
      RegQueryStringValue(Root, 'Software\Classes\' + ProgId + '\shell\open\command', '', OpenCommand) then begin
    { Blender's Windows registration quotes its launcher path before the file argument. }
    OpenCommand := Trim(OpenCommand);
    if Copy(OpenCommand, 1, 1) = '"' then begin
      OpenCommand := Copy(OpenCommand, 2, Length(OpenCommand));
      ClosingQuote := Pos('"', OpenCommand);
      if ClosingQuote > 0 then begin
        Exe := Copy(OpenCommand, 1, ClosingQuote - 1);
        if SameText(ExtractFileName(Exe), 'blender-launcher.exe') then
          Exe := ExtractFilePath(Exe) + 'blender.exe';
        AddBlenderCandidate(Exe);
      end;
    end;
  end;
  Subkey := 'Software\Microsoft\Windows\CurrentVersion\Uninstall';
  if not RegGetSubkeyNames(Root, Subkey, Entries) then Exit;
  for I := 0 to GetArrayLength(Entries) - 1 do begin
    if RegQueryStringValue(Root, Subkey + '\' + Entries[I], 'DisplayName', DisplayName) and
        (SameText(DisplayName, 'Blender') or SameText(Copy(DisplayName, 1, 8), 'Blender ')) and
        RegQueryStringValue(Root, Subkey + '\' + Entries[I], 'InstallLocation', InstallLocation) and
        (Trim(InstallLocation) <> '') then
      AddBlenderCandidate(AddBackslash(RemoveQuotes(Trim(InstallLocation))) + 'blender.exe');
  end;
end;

procedure SelectDiscoveredBlender(Sender: TObject);
begin
  if BlenderChoices.ItemIndex >= 0 then
    if not SameText(BlenderPage.Values[0], BlenderChoices.Items[BlenderChoices.ItemIndex]) then
      BlenderPage.Values[0] := BlenderChoices.Items[BlenderChoices.ItemIndex];
end;

procedure UpdateDiscoveredBlenderSelection(Sender: TObject);
var
  Major, Minor, Revision, Build: Word;
begin
  BlenderChoices.ItemIndex := BlenderChoices.Items.IndexOf(BlenderPage.Values[0]);
  BlenderSupportNotice.Visible := SameText(ExtractFileName(BlenderPage.Values[0]), 'blender.exe') and
    GetVersionComponents(BlenderPage.Values[0], Major, Minor, Revision, Build) and
    PermittedBlender(Major) and not SupportedBlender(Major, Minor);
  if BlenderSupportNotice.Visible then begin
    if ExperimentalBlender(Major, Minor) then
      BlenderSupportNotice.Caption := 'Experimental Blender version. Basic compatibility was tested.'
    else
      BlenderSupportNotice.Caption := 'Newer Blender version selected. Setup will check required features. This version has not been officially tested.';
  end;
end;

function BlenderSelectionError(): String;
var
  Exe: String;
  Major, Minor, Revision, Build: Word;
  Started: Int64;
begin
  Started := StartStage('blender-preflight');
  Exe := BlenderPage.Values[0];
  Result := '';
  if not SameText(ExtractFileName(Exe), 'blender.exe') or not FileExists(Exe) then
    Result := 'Browse to blender.exe. Blender 5.2.x and 5.3.x are supported, and 5.0.x and 5.1.x are experimental.'
  else if not GetVersionComponents(Exe, Major, Minor, Revision, Build) then
    Result := 'Setup could not read the selected Blender version. Choose Blender 5.0 or newer.'
  else if not PermittedBlender(Major) then
    Result := Format('The selected executable is Blender %d.%d.%d. StudioFree requires Blender 5.0 or newer.', [Major, Minor, Revision]);
  if Result = '' then begin
    Log(Format('StudioFree selected Blender %d.%d.%d at %s', [Major, Minor, Revision, Exe]));
    if not SupportedBlender(Major, Minor) then Log(BlenderSupportNotice.Caption);
  end;
  FinishStage('blender-preflight', Started, Result = '');
end;

procedure AuthenticationStatus(const S: String; const Error, FirstLine: Boolean);
var
  Caption: String;
begin
  Log(S);
  if Error then Exit;
  if S = 'STUDIOFREE_AUTH=manifest' then
    Caption := 'Authenticating StudioFree package manifest...'
  else if Pos('STUDIOFREE_AUTH=files ', S) = 1 then
    Caption := 'Verifying package files (' + Copy(S, Length('STUDIOFREE_AUTH=files ') + 1, Length(S)) + ')...'
  else if S = 'STUDIOFREE_AUTH=inventory' then
    Caption := 'Checking the package for undeclared files...'
  else Exit;
  if IsUninstaller then SetUninstallStatus(Caption) else SetInstallStatus(Caption);
end;

procedure MaintenanceStatus(const S: String; const Error, FirstLine: Boolean);
begin
  if Error or (Pos('STUDIOFREE_STAGE=', S) <> 1) then Exit;
  Log(S);
  if S = 'STUDIOFREE_STAGE=blender-version' then
    SetInstallStatus('Checking the Blender version and required features...')
  else if S = 'STUDIOFREE_STAGE=verify-incoming' then
    SetInstallStatus('Verifying the package inventory...')
  else if S = 'STUDIOFREE_STAGE=blender-repository' then
    SetInstallStatus('Checking the Blender extension repository...')
  else if S = 'STUDIOFREE_STAGE=release-copy' then
    SetInstallStatus('Copying the verified runtime into the release folder...')
  else if S = 'STUDIOFREE_STAGE=repair-files' then
    SetInstallStatus('Checking and repairing installed runtime files...')
  else if S = 'STUDIOFREE_STAGE=verify-staged' then
    SetInstallStatus('Verifying the installed runtime files...')
  else if S = 'STUDIOFREE_STAGE=engine-check' then
    SetInstallStatus('Checking the StudioFree engine...')
  else if S = 'STUDIOFREE_STAGE=blender-integration' then
    SetInstallStatus('Installing and enabling the StudioFree Blender extension...')
  else if S = 'STUDIOFREE_STAGE=runtime-configuration' then
    SetInstallStatus('Saving the StudioFree runtime configuration...');
end;

function MaintenanceRoots(): String;
begin
  Result := ' --managed-profile --program-root "' + ExpandConstant('{#StudioFreeProgram}') +
    '" --data-root "' + ExpandConstant('{#StudioFreeData}') + '"';
#ifdef InternalValidation
  Result := Result + ' --internal-validation';
#endif
end;

procedure InitializeWizard;
var
  DetectedLabel: TNewStaticText;
  PreviousBlender: String;
begin
  BlenderPage := CreateInputFilePage(wpWelcome,
    'Select Blender',
    'StudioFree MoCap is installed into your Blender user extension repository.',
    'Choose Blender 5.2 or 5.3 for official support. Blender 5.0 and 5.1 are experimental. Newer versions are allowed after a feature check. Browse for any eligible installation.');
  BlenderPage.Add('Blender executable:', 'Executables|*.exe', '.exe');
  BlenderChoices := TNewComboBox.Create(BlenderPage);
  BlenderChoices.Parent := BlenderPage.Surface;
  BlenderChoices.Style := csDropDownList;
  BlenderChoices.Width := BlenderPage.SurfaceWidth;
  BlenderChoices.OnChange := @SelectDiscoveredBlender;
  PreviousBlender := GetPreviousData('BlenderExecutable', '');
  AddBlenderCandidate(PreviousBlender);
  DiscoverStandardBlender('5.3');
  DiscoverStandardBlender('5.2');
  DiscoverStandardBlender('5.1');
  DiscoverStandardBlender('5.0');
  DiscoverBlenderInRegistry(HKCU);
  DiscoverBlenderInRegistry(HKLM64);
  DiscoverBlenderInRegistry(HKLM32);
  BlenderChoices.Visible := BlenderChoices.Items.Count > 0;
  BlenderSupportNotice := TNewStaticText.Create(BlenderPage);
  BlenderSupportNotice.Parent := BlenderPage.Surface;
  BlenderSupportNotice.AutoSize := False;
  BlenderSupportNotice.WordWrap := True;
  BlenderSupportNotice.Width := BlenderPage.SurfaceWidth;
  BlenderSupportNotice.Height := ScaleY(35);
  BlenderSupportNotice.Top := BlenderPage.Edits[0].Top + BlenderPage.Edits[0].Height + ScaleY(16);
  BlenderSupportNotice.Caption := 'Experimental Blender version selected. Basic compatibility was tested. We recommend Blender 5.2 or 5.3 for production projects.';
  if BlenderChoices.Visible then begin
    DetectedLabel := TNewStaticText.Create(BlenderPage);
    DetectedLabel.Parent := BlenderPage.Surface;
    DetectedLabel.AutoSize := True;
    DetectedLabel.Caption := 'Detected installations:';
    DetectedLabel.Top := BlenderSupportNotice.Top;
    BlenderChoices.Top := DetectedLabel.Top + DetectedLabel.Height + ScaleY(4);
    BlenderSupportNotice.Top := BlenderChoices.Top + BlenderChoices.Height + ScaleY(8);
    BlenderChoices.ItemIndex := 0;
    SelectDiscoveredBlender(BlenderChoices);
  end;
  BlenderPage.Edits[0].OnChange := @UpdateDiscoveredBlenderSelection;
  UpdateDiscoveredBlenderSelection(BlenderPage.Edits[0]);
end;

procedure RegisterPreviousData(PreviousDataKey: Integer);
begin
  SetPreviousData(PreviousDataKey, 'BlenderExecutable', BlenderPage.Values[0]);
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  SelectionError: String;
begin
  Result := True;
  if CurPageID = BlenderPage.ID then begin
    SelectionError := BlenderSelectionError();
    if SelectionError <> '' then begin
      MsgBox(SelectionError, mbError, MB_OK);
      Result := False;
    end else if not FileExists(ExpandConstant('{src}\payload\control\python.exe')) then begin
      MsgBox('The offline StudioFree control runtime is missing. Extract the complete distribution ZIP and retry.', mbError, MB_OK);
      Result := False;
    end;
  end;
end;

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  ExitCode: Integer;
  Params: String;
begin
  NeedsRestart := False;
  Result := BlenderSelectionError();
  if Result <> '' then Exit;
  if not SameText(ExpandConstant('{app}'), ExpandConstant('{#StudioFreeInstaller}')) then begin
    Result := 'StudioFree must use its dedicated per-user installation directory.';
    Exit;
  end;
  ExtractTemporaryFile('verify_sidecar.ps1');
  Params := '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' +
    ExpandConstant('{tmp}\verify_sidecar.ps1') + '" -InstallTarget "' +
    ExpandConstant('{app}\payload') + '"';
  if (not Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
      Params, '', SW_HIDE, ewWaitUntilTerminated, ExitCode)) or (ExitCode <> 0) then begin
    Result := 'Installation target contains a link or cannot be validated. Choose a clean StudioFree installation directory.';
    Exit;
  end;
  if not Exec(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
    '-NoProfile -NonInteractive -Command "if (Get-Process blender -ErrorAction SilentlyContinue) { exit 5 } else { exit 0 }"',
    '', SW_HIDE, ewWaitUntilTerminated, ExitCode) then begin
    Result := 'Could not check whether Blender is running. Close Blender and retry.';
  end else if ExitCode = 5 then begin
    Result := 'Close Blender before installing StudioFree MoCap. Your unsaved Blender work will not be closed automatically.';
  end else if ExitCode <> 0 then begin
    Result := 'Blender process check failed. Close Blender and retry.';
  end;
end;

procedure CurStepChanged(CurStep: TSetupStep);
var
  ExitCode: Integer;
  Params: String;
  Started: Int64;
  Succeeded: Boolean;
begin
  if CurStep = ssInstall then begin
    Log('StudioFree sidecar copy source=' + ExpandConstant('{src}\payload') +
      ' destination=' + ExpandConstant('{app}\payload'));
    CopyStarted := StartStage('payload-copy');
    CopyTimingActive := True;
    SetInstallStatus('Copying the offline StudioFree package...');
    Exit;
  end;
  if CurStep <> ssPostInstall then Exit;
  CopyTimingActive := False;
  FinishStage('payload-copy', CopyStarted, True);
  WizardForm.FilenameLabel.Caption := '';
  WizardForm.ProgressGauge.Style := npbstMarquee;
  SetInstallStatus('Authenticating StudioFree MoCap package...');
  ExtractTemporaryFile('verify_sidecar.ps1');
  Params := '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' +
    ExpandConstant('{tmp}\verify_sidecar.ps1') + '" -Payload "' +
    ExpandConstant('{app}\payload') + '" -ExpectedManifestSha256 "{#ExpectedPackageSHA256}" -ShowProgress';
  Started := StartStage('authentication');
  Succeeded := False;
  try
    Succeeded := ExecAndLogOutput(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
      Params, '', SW_HIDE, ewWaitUntilTerminated, ExitCode, @AuthenticationStatus) and (ExitCode = 0);
  finally
    FinishStage('authentication', Started, Succeeded);
    if not Succeeded then begin
      WizardForm.ProgressGauge.Position := WizardForm.ProgressGauge.Min;
      WizardForm.ProgressGauge.Style := npbstNormal;
    end;
  end;
  if not Succeeded then begin
    MsgBox('StudioFree MoCap package authentication failed. No package code was started. Re-extract the complete distribution ZIP and retry.', mbError, MB_OK);
    RaiseException('StudioFree MoCap package authentication failed.');
  end;
  SetInstallStatus('Starting StudioFree maintenance...');
  Params := '-I -B "' + ExpandConstant('{app}\payload\maintenance\studiofree_maintenance.py') + '" apply' +
    ' --payload "' + ExpandConstant('{app}\payload') + '"' + MaintenanceRoots() +
    ' --blender "' + BlenderPage.Values[0] + '"';
  Started := StartStage('maintenance');
  Succeeded := False;
  try
    Succeeded := ExecAndLogOutput(ExpandConstant('{app}\payload\control\python.exe'),
      Params, '', SW_HIDE, ewWaitUntilTerminated, ExitCode, @MaintenanceStatus) and (ExitCode = 0);
  finally
    FinishStage('maintenance', Started, Succeeded);
    if Succeeded then
      WizardForm.ProgressGauge.Position := WizardForm.ProgressGauge.Max
    else
      WizardForm.ProgressGauge.Position := WizardForm.ProgressGauge.Min;
    WizardForm.ProgressGauge.Style := npbstNormal;
  end;
  if not Succeeded then begin
    MsgBox('StudioFree MoCap installation did not finish. See %LOCALAPPDATA%\{#StudioFreeRoot}\logs\maintenance.jsonl for details.', mbError, MB_OK);
    RaiseException('StudioFree MoCap maintenance failed.');
  end;
end;

procedure DeinitializeSetup();
begin
  if CopyTimingActive then
    FinishStage('payload-copy', CopyStarted, False);
end;

function InitializeUninstall(): Boolean;
begin
  { Inno already holds the uninstall log exclusively. Leave its confirmation
    ahead of all payload reads and managed cleanup. }
  Result := SameText(ExpandConstant('{app}'), ExpandConstant('{#StudioFreeInstaller}'));
  if not Result then
    MsgBox('The StudioFree installation directory does not match this uninstaller.', mbError, MB_OK);
end;

procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  ExitCode: Integer;
  PythonExe, Params: String;
  Started: Int64;
  Succeeded: Boolean;
begin
  if CurUninstallStep <> usUninstall then Exit;
  { This step runs after confirmation and form display, before Inno removes
    files or registry entries. An exception here aborts native removal. }
  UninstallProgressForm.ProgressBar.Style := npbstMarquee;
  SetUninstallStatus('Checking the installed package verifier...');
  if not FileExists(ExpandConstant('{app}\verify_sidecar.ps1')) or
      not SameText(GetSHA256OfFile(ExpandConstant('{app}\verify_sidecar.ps1')), '{#VerifierSHA256}') then
    RaiseException('The installed package verifier is missing or changed. Repair StudioFree before uninstalling.');
  SetUninstallStatus('Authenticating the installed StudioFree package...');
  Params := '-NoProfile -NonInteractive -ExecutionPolicy Bypass -File "' +
    ExpandConstant('{app}\verify_sidecar.ps1') + '" -Payload "' +
    ExpandConstant('{app}\payload') + '" -ExpectedManifestSha256 "{#ExpectedPackageSHA256}" -ShowProgress';
  Started := StartStage('uninstall-authentication');
  Succeeded := ExecAndLogOutput(ExpandConstant('{sys}\WindowsPowerShell\v1.0\powershell.exe'),
    Params, '', SW_HIDE, ewWaitUntilTerminated, ExitCode, @AuthenticationStatus) and (ExitCode = 0);
  FinishStage('uninstall-authentication', Started, Succeeded);
  if not Succeeded then
    RaiseException('Installed package authentication failed. No package code was started. Repair StudioFree before uninstalling.');
  PythonExe := ExpandConstant('{app}\payload\control\python.exe');
  if not FileExists(PythonExe) then
    RaiseException('The StudioFree control runtime is missing. Repair StudioFree before uninstalling.');
  SetUninstallStatus('Removing the Blender extension and StudioFree files...');
  Params := '-I -B "' + ExpandConstant('{app}\payload\maintenance\studiofree_maintenance.py') + '" uninstall' + MaintenanceRoots();
  Started := StartStage('uninstall-maintenance');
  Succeeded := ExecAndLogOutput(PythonExe, Params, '', SW_HIDE, ewWaitUntilTerminated, ExitCode, nil) and (ExitCode = 0);
  FinishStage('uninstall-maintenance', Started, Succeeded);
  if not Succeeded then
    RaiseException('StudioFree cleanup failed. See %LOCALAPPDATA%\{#StudioFreeRoot}\logs\maintenance.jsonl before retrying.');
  SetUninstallStatus('Removing remaining installer files and the Windows app entry...');
  UninstallProgressForm.ProgressBar.Style := npbstNormal;
end;
