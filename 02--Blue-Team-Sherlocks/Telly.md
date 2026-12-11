# Telly — Hack The Box Sherlock (DFIR & Network Forensics)

* **Category:** SOC / Network Forensics / Incident Response
* **Difficulty:** Easy
* **Artifact Analyzed:** `monitoringservice_export_202610AM-11AM.pcapng`
* **Focus Areas:** PCAP Analysis (Wireshark) | Telnet Exploitation (`CVE-2026-24061`) | Backdoor & Persistence Hunting | Database Exfiltration
* **Date Completed:** 2026-12-11

---

## 1. Executive Summary & Scenario
A Data Loss Prevention (DLP) alert flagged potential data exfiltration originating from a low-traffic backup server (`backup-secondary`). Acting as a Junior DFIR Analyst, I analyzed a 1-hour network packet capture (`.pcapng`) to reconstruct the full intrusion lifecycle. Investigation revealed that an external threat actor exploited an exposed legacy **Telnet** service (`CVE-2026-24061`) via environment variable injection to gain immediate `root` access, created a rogue backdoor user (`cleanupsvc`), deployed a persistence script, and exfiltrated an internal SQLite database over the network.

---

## 2. Investigative Methodology & Timeline

### Step 1: Protocol & Stream Triage (`Wireshark`)
* **Display Filters Used:**
  ```text
  telnet
  tcp.stream eq 0
  http || ftp || dns
  ```
![image1](/images/telly/3.png)
![!image2](/images/telly/2.png)
* **Initial Access Identification:** Following the initial Telnet TCP stream revealed environment variable abuse (`NEW_ENVIRON` / `USER=-f root`) characteristic of **CVE-2026-24061**, granting the attacker an unauthenticated remote `root` shell on `backup-secondary` at `2026-01-27 10:39:28 UTC`.

### Step 2: Post-Exploitation & Persistence Tracking
* **Backdoor Account Creation:** Inspecting the attacker's interactive shell commands in the TCP stream uncovered the creation of a privileged local user:
  ```bash
  sudo useradd -m -s /bin/bash cleanupsvc; echo "cleanupsvc:YouKnowWhoiam69" | sudo chpasswd
  ```
![!image3](/images/telly/4.png)
![!image4](/images/telly/5.png)
![!image5](/images/telly/6.png)

* **Persistence Mechanism:** Traced outbound HTTP/curl traffic where the attacker downloaded and scheduled a secondary persistence script to maintain C2 access.

### Step 3: Data Exfiltration & Impact Assessment
* **Object Extraction (`Wireshark` → `File > Export Objects`):** Identified an outbound file transfer containing a **SQLite database**.
* **Database Inspection (`sqlite3`):**
  ```bash
  sqlite3 exfiltrated_backup.db ".tables"
  sqlite3 exfiltrated_backup.db "SELECT * FROM <TABLE_NAME>;"
  ```
  ![!image6](/images/telly/7.png)

* **Impact:** Confirmed unauthorized exfiltration of sensitive backup records and credentials.

---

## 3. Indicators of Compromise (IoCs)

| Type | Indicator | Context / Role in Attack |
| :--- | :--- | :--- |
| **Vulnerability** | `CVE-2026-24061` | Telnet daemon authentication bypass via environment variables |
| **Compromised Host** | `backup-secondary` | Target Ubuntu 24.04.3 backup server |
| **Rogue Account** | `cleanupsvc` | Backdoor user added to `/etc/passwd` and `/etc/shadow` |
| **Exfiltrated Artifact** | `*.db` / `*.sqlite` | Backup SQLite database transferred to C2 infrastructure |

---

## 4. MITRE ATT&CK Mapping
* **Initial Access:** `T1190` — Exploit Public-Facing Application (Exposed Telnet Service)
* **Persistence:** `T1136.001` — Create Account: Local Account (`cleanupsvc`)
* **Exfiltration:** `T1041` — Exfiltration Over C2 Channel

---

## 5. Defensive Remediation & Detection (SOC & Cloud/AI Lens)

### How to Fix
1. **Decommission Legacy Cleartext Protocols:** Immediately disable `telnetd` across all servers and enforce **SSH** with key-based authentication and strict firewall/Security Group allow-lists.
2. **Patch & Harden Backup Infrastructure:** Apply vendor security patches for `CVE-2026-24061` and isolate backup servers inside segmented management subnets with zero direct internet exposure.
3. **Eradicate Persistence:** Remove the unauthorized `cleanupsvc` account (`userdel -r cleanupsvc`), audit cron jobs/systemd timers, and rotate all credentials stored inside the exfiltrated SQLite database.


