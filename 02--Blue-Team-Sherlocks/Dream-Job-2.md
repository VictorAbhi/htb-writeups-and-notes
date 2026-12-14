# Dream Job-2 — Hack The Box Sherlock (Threat Intelligence & Malware Triage)

* **Category:** Cyber Threat Intelligence (CTI) / Static Malware Analysis
* **Difficulty:** Very Easy / Easy
* **Threat Actor Tracked:** Lazarus Group (*Operation Dream Job*)
* **Artifacts Analyzed:** Malicious ISO payload (`InternalViewer.exe`), weaponized Office documents (`*.docx`, `*.dotm`)
* **Focus Areas:** MITRE ATT&CK Threat Profiling | VirusTotal OSINT | VBA Macro Deobfuscation (`olevba`) | IoC Extraction
* **Date Completed:** 2026-12-14

---

## 1. Executive Summary & Scenario
Acting as a **Threat Intelligence Analyst**, I investigated custom malware families and spear-phishing lures deployed by the **Lazarus Group** during *Operation Dream Job*. Combining open-source threat intelligence (**MITRE ATT&CK** and **VirusTotal**) with static document analysis (`olevba`), I profiled the evasion and encryption behaviors of the **DRATzarus** and **Torisma** malware strains, analyzed a trojanized ISO lure (`InternalViewer.exe` / masqueraded `SumatraPDF.exe`), and extracted remote staging URLs and persistence paths from malicious VBA macros.

---

## 2. Threat Actor & Malware Profiling (MITRE ATT&CK)

### DRATzarus (`S0694`) & Torisma (`S0678`)
* **Malware Lineage:** Mapped **DRATzarus** to prior Lazarus tooling (**Bankshot**) via MITRE ATT&CK.
* **Anti-Analysis / Evasion:** Identified anti-debugging check via Windows API `IsDebuggerPresent` (`T1622`).
* **C2 Encryption & Obfuscation:** Documented **Torisma** C2 encryption combining `XOR` with `VEST-32`, alongside `LZ4` compression packing (`T1027.002`) to hinder static signature detection.

---

## 3. Static Artifact & Document Analysis

### Step 1: ISO & Binary Hash Triage (`VirusTotal` / `sha256sum`)
* **Artifact Inspection:** Extracted the challenge archive in an isolated analysis VM and computed file hashes without executing binaries.
* **Findings:**
  * Identified dropped binary `InternalViewer.exe` inside the ISO container—a renamed/masqueraded version of `SumatraPDF.exe` packed with **UPX** (*Ultimate Packer for Executables*) and first seen in the wild on `2020-08-13 08:44:50 UTC`.

### Step 2: Weaponized Office Document & VBA Macro Deobfuscation (`olevba`)
* **Metadata & Macro Extraction:**
```bash
# Inspect document metadata and extract/deobfuscate embedded VBA macros
exiftool Salary_Lockheed_Martin_job_opportunities_confidential.docx
olevba --decode 17.dotm > decoded_macro.txt
```
* **Findings:**
  * Identified remote payload staging URL embedded in the phishing lure: `https://markettrendingcenter[.]com/lk_job_oppor.docx`.
  * Decoded obfuscated `chr()` / string concatenation routines in `17.dotm`, revealing checks for `\AppData\Local\Microsoft\Notice` and target file `wsuser.db`.

---

## 4. Indicators of Compromise (IoCs)

| Type | Indicator | Context / Role in Campaign |
| :--- | :--- | :--- |
| **Threat Actor** | Lazarus Group | APT behind *Operation Dream Job* spear-phishing campaign |
| **Malware Families** | `DRATzarus`, `Torisma` | Custom backdoors utilizing `IsDebuggerPresent`, `XOR` + `VEST-32`, and `LZ4` |
| **Malicious Binary** | `InternalViewer.exe` | Trojanized `SumatraPDF.exe` (UPX-packed) delivered via ISO |
| **C2 / Staging URL** | `https://markettrendingcenter[.]com/lk_job_oppor.docx` | Remote template/payload fetch URL inside weaponized lure |
| **Host Artifact** | `%LOCALAPPDATA%\Microsoft\Notice\wsuser.db` | Local directory/database checked by malicious macro |

---

## 5. MITRE ATT&CK Mapping
* **Initial Access:** `T1566.001` — Phishing: Spearphishing Attachment (Weaponized `.docx`/`.dotm` & `.iso` lures)
* **Defense Evasion:** `T1027.002` — Obfuscated Files or Information: Software Packing (`UPX` / `LZ4`) & `T1622` — Debugger Evasion (`IsDebuggerPresent`)
* **Masquerading:** `T1036.005` — Match Legitimate Name or Location (`SumatraPDF.exe` renamed to `InternalViewer.exe`)
* **Command and Control:** `T1573` — Encrypted Channel (`XOR` + `VEST-32`)

---

## 6. Defensive Remediation & Detection (SOC & Enterprise Lens)

### How to Fix
1. **Block High-Risk Attachment Containers & Macros:** Enforce email gateway policies blocking `.iso`, `.img`, and macro-enabled Office templates (`.dotm`) from external senders, and enable Microsoft's **Mark-of-the-Web (MotW)** macro blocking by default.
2. **Application Allow-Listing:** Restrict execution of unapproved binaries from user-writable paths (`%TEMP%`, `%LOCALAPPDATA%`, mounted ISOs) using AppLocker or Windows Defender Application Control (WDAC).
3. **Egress Filtering & DNS Sinkholing:** Block outbound HTTP/S requests initiated directly by Microsoft Office processes (`winword.exe`) and ingest Lazarus CTI feeds into DNS/proxy blocklists.

### Detection Engineering (Sysmon / EDR Rules)
* **Process Creation (`Sysmon Event ID 1`):** Alert whenever `winword.exe` spawns child processes (`cmd.exe`, `powershell.exe`, `mshta.exe`) or initiates outbound network connections (`Sysmon Event ID 3`) to external domains.
* **File Creation (`Sysmon Event ID 11`):** Monitor for unexpected `.dotm` templates or database drops inside `%LOCALAPPDATA%\Microsoft\Notice\`.

### AI & Cloud Security Takeaway
* Modern spear-phishing and social-engineering campaigns increasingly target **AI/ML engineers and cloud architects** with fake recruiter lures ("Dream Job" themes) to steal developer workstation credentials, cloud CLI tokens (`~/.aws/credentials`), and SSH keys—making endpoint isolation, hardware MFA, and short-lived IAM session tokens essential defenses.
