import { useState, useEffect, useCallback } from "react";
import { useNavigate } from "react-router-dom";
import JobCard from "./JobCard";
import JobCardEx from "./JobCardEx";
import Settings from "./Settings";



interface Machine { 
  id: number; 
  name: string;
  processId?: number;
}
interface Shift { id: number; name: string; }
interface Process { id: number; name: string; }
interface PageData { processes: Process[]; machines: Machine[]; shifts: Shift[]; }

// Process ID mapping
const PROCESS_IDS = {
  BAGGING: 24,
  EXTRUDING: 23,
  PRINTING: 48
};


const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

function getAutoProcess(machineName: string): number {
  const n = machineName.toLowerCase();
  console.log(`[AutoDetect] Machine: "${machineName}" -> lowercase: "${n}"`);
  
  // Only check for extruder
  if (n.includes("extruder")) {
    console.log(`[AutoDetect] ✅ Matched EXTRUDER -> Process ID: ${PROCESS_IDS.EXTRUDING}`);
    return PROCESS_IDS.EXTRUDING;
  }
  
  // EVERYTHING else (side seal, printer, hover, perforated, etc.) goes to BAGGING
  console.log(`[AutoDetect] ✅ Default to BAGGING -> Process ID: ${PROCESS_IDS.BAGGING}`);
  return PROCESS_IDS.BAGGING;
}

function getProcessName(processId: number): string {
  if (processId === PROCESS_IDS.EXTRUDING) {
    return "extruding";
  }
  if (processId === PROCESS_IDS.PRINTING) {
    return "printing";
  }
  return "bagging";
}

function getAutoShift(shifts: Shift[]): number {
  const hour = new Date().getHours();
  const name = hour >= 6 && hour < 18 ? "day" : "night";
  const match = shifts.find((s) => s.name.toLowerCase().includes(name));
  return match ? match.id : (hour >= 6 && hour < 18 ? 30 : 31);
}

export default function Login() {
  const navigate = useNavigate();
  const [showJobcardComponent, setShowJobcardComponent] = useState(false);
  const [showSettings, setShowSettings] = useState(false);
  const [useExtrudingComponent, setUseExtrudingComponent] = useState(false);
  const [userId, setUserId] = useState("");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [packer, setPacker] = useState("None");
  const [processId, setProcessId] = useState("");
  const [machineId, setMachineId] = useState("0");
  const [shiftId, setShiftId] = useState("");
  const [jobcardId, setJobcardId] = useState("");
  const [showUserFields, setShowUserFields] = useState(false);
  const [showJobcard, setShowJobcard] = useState(false);
  const [showProcess, setShowProcess] = useState(false);
  const [pageData, setPageData] = useState<PageData>({ processes: [], machines: [], shifts: [] });
  const [alert, setAlert] = useState<{ msg: string } | null>(null);
  const [loading, setLoading] = useState(false);
  const [rebootMsg, setRebootMsg] = useState("");
  const [processName, setProcessName] = useState("");
  const [filteredMachines, setFilteredMachines] = useState<Machine[]>([]);
  const [currentTime, setCurrentTime] = useState(new Date());
  const [sessionData, setSessionData] = useState<any>(null);

  // Update clock every second
  useEffect(() => {
    const timer = setInterval(() => {
      setCurrentTime(new Date());
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get("error_msg")) setAlert({ msg: "Invalid Details. Please try again." });
    
    fetchPageData();
    fetchSettingsAndFilterMachines();
  }, []);

  const fetchPageData = async () => {
    try {
      const response = await  fetch(`${API_URL}/page-data`);
      const data: PageData = await response.json();
      setPageData(data);
      setShiftId(String(getAutoShift(data.shifts)));
    } catch (error) {
      console.error("Error fetching page data:", error);
    }
  };

  const fetchSettingsAndFilterMachines = async () => {
    try {
      const response = await fetch(`${API_URL}/api/machines-by-process`);
      if (response.ok) {
        const data = await response.json();
        console.log("Filtered machines:", data);
        setFilteredMachines(data.machines);
      }
    } catch (error) {
      console.error("Error fetching machines by process:", error);
      if (pageData.machines.length > 0) {
        setFilteredMachines(pageData.machines);
      }
    }
  };

  const setupInactivity = useCallback(() => {
    let timer: ReturnType<typeof setTimeout>;
    const reset = () => { clearTimeout(timer); timer = setTimeout(() => window.location.reload(), 30000 * 1000); };
    document.addEventListener("mousemove", reset);
    reset();
    return () => { clearTimeout(timer); document.removeEventListener("mousemove", reset); };
  }, []);

  useEffect(() => setupInactivity(), [setupInactivity]);

  const handleUserBlur = async () => {
    if (!userId) return;
    try {
      const res = await fetch(`${API_URL}/userDetails`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ userId }),
      });
      
      const data = await res.json();
      
      if (data.error) { 
        setAlert({ msg: "Invalid User ID" }); 
        setUserId(""); 
        return; 
      }
      
      setUsername(data.name || "");
      setPassword(data.other || "");
      setShowUserFields(true);
      
    } catch (error) {
      console.error("Error fetching user details:", error);
      setAlert({ msg: "Could not connect to server." });
    }
  };

  const handleMachineChange = (val: string) => {
    console.log(`[MachineChange] Selected machine ID: ${val}`);
    setMachineId(val);
    
    if (val === "0") { 
      setShowJobcard(false); 
      setShowProcess(false); 
      setProcessId("");
      setProcessName("");
      return; 
    }

    const machine = pageData.machines.find((m) => String(m.id) === val);
    if (!machine) {
      console.log(`[MachineChange] Machine not found for ID: ${val}`);
      return;
    }
    
    console.log(`[MachineChange] Machine found: ${machine.name}, processId: ${machine.processId}`);

    if (machine.processId && machine.processId !== 0) {
      console.log(`[MachineChange] Machine has processId: ${machine.processId}`);
      setProcessId(String(machine.processId));
      setProcessName(getProcessName(machine.processId));
      setShowProcess(false);
    } 
    else {
      console.log(`[MachineChange] Machine has no processId, using auto-detection for: "${machine.name}"`);
      const autoProcId = getAutoProcess(machine.name);
      console.log(`[MachineChange] Auto-detected process ID: ${autoProcId}, Name: ${getProcessName(autoProcId)}`);
      setProcessId(String(autoProcId));
      setProcessName(getProcessName(autoProcId));
      setShowProcess(false);
    }

    setShowJobcard(true);
    setTimeout(() => document.getElementById("jobcardId")?.focus(), 100);
  };

  const handleProcessChange = (val: string) => {
    setProcessId(val);
    const selectedProcess = pageData.processes.find((p) => String(p.id) === val);
    setProcessName(selectedProcess?.name.toLowerCase() || "");
  };

  const handleReboot = async () => {
    if (!window.confirm("Reboot the Raspberry Pi?")) return;
    try {
      const res = await fetch(`${API_URL}/reboot`, { method: "POST" });
      const data = await res.json();
      setRebootMsg(data.message);
    } catch (e) { setRebootMsg("Error: " + e); }
  };

  const handleOpenSettings = () => {
    setShowSettings(true);
  };

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();
  
    if (!userId) {
      setAlert({ msg: "Worker ID is required" });
      return;
    }
  
    if (!username) {
      setAlert({ msg: "Username is required" });
      return;
    }
  
    if (!machineId || machineId === "0") {
      setAlert({ msg: "Please select a machine" });
      return;
    }
  
    if (!processId) {
      setAlert({ msg: "Process is required" });
      return;
    }
  
    if (!jobcardId) {
      setAlert({ msg: "Jobcard ID is required" });
      return;
    }
  
    if (!shiftId) {
      setAlert({ msg: "Shift is required" });
      return;
    }
  
    setLoading(true);
  
    const payload = {
      username,
      password,
      packer: packer || "None",
      machineId,
      jobcardId,
      shiftId,
      processId,
    };
  
    console.log("=== LOGIN PAYLOAD ===");
    console.log(payload);
    console.log("Process Name:", processName);
    console.log("=====================");
  
    try {
      const res = await fetch(`${API_URL}/api_login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
  
      console.log("HTTP Status:", res.status);
      console.log("HTTP OK:", res.ok);
  
      // IMPORTANT: read body ONLY ONCE
      const data = await res.json();
  
      console.log("=== SERVER RESPONSE ===");
      console.log(data);
      console.log("=======================");
  
      if (res.ok && data.success) {

        setSessionData(data);

        const isExtruding =
          processName === "extruding" ||
          processId === String(PROCESS_IDS.EXTRUDING);
  
        setUseExtrudingComponent(isExtruding);
        setShowJobcardComponent(true);
      } else {
        setAlert({ msg: data.error || "Login failed" });
      }
    } catch (err) {
      console.error("LOGIN ERROR:", err);
      setAlert({ msg: "Could not connect to server." });
    } finally {
      setLoading(false);
    }
  };

  // Format time for display
  const formattedTime = currentTime.toLocaleTimeString('en-GB', { 
    hour: '2-digit', 
    minute: '2-digit', 
    second: '2-digit' 
  });
  
  const formattedDate = currentTime.toLocaleDateString('en-GB', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric'
  });

  if (showSettings) {
    return <Settings />;
  }

  if (showJobcardComponent) {
    if (useExtrudingComponent) {
      return (
        <JobCardEx
        sessionData={sessionData}
        />
      );
    } else {
      return (
        <JobCard
          sessionData={sessionData}
        />
      );
    }
  }

  return (
    <div style={s.page}>
      {/* Large Clock in Bottom Right Corner */}
      <div style={s.clockContainer}>
        <div style={s.clockTime}>{formattedTime}</div>
        <div style={s.clockDate}>{formattedDate}</div>
      </div>

      {alert && (
        <div style={s.overlay} onClick={() => setAlert(null)}>
          <div style={s.alertBox} onClick={(e) => e.stopPropagation()}>
            <div style={s.alertIcon}>✕</div>
            <p style={s.alertMsg}>{alert.msg}</p>
            <button style={s.alertBtn} onClick={() => setAlert(null)}>OK</button>
          </div>
        </div>
      )}

      <div style={s.wrap}>
        <div style={s.card}>
          <div style={s.cardHeader}>
            <span style={s.cardTitle}>Production</span>
            <div style={s.headerBtns}>
              <button type="button" style={s.iconBtn} onClick={() => window.location.reload()} title="Refresh">↻</button>
              <button type="button" style={s.iconBtn} onClick={handleOpenSettings} title="Settings">⚙</button>
              <button type="button" style={{ ...s.iconBtn, ...s.rebootBtn }} onClick={handleReboot} title="Reboot">⏻</button>
            </div>
          </div>
          {rebootMsg && <p style={s.rebootMsg}>{rebootMsg}</p>}
          
          <form onSubmit={handleSubmit} style={s.form}>
            <input type="hidden" value={username} name="username" />
            <input type="hidden" value={password} name="password" />
            <input type="hidden" value={shiftId} name="shiftId" />
            <input type="hidden" value={processId} name="processId" />

            <div style={s.row}>
              <label style={s.lbl}>Worker ID</label>
              <input style={s.inp} type="text" value={userId}
                onChange={(e) => setUserId(e.target.value)}
                onBlur={handleUserBlur} placeholder="Scan or type ID" autoFocus disabled={loading} />
            </div>

            {showUserFields && (<>
              <div style={s.row}>
                <label style={s.lbl}>Packer</label>
                <input style={s.inp} type="text" value={packer}
                  onChange={(e) => setPacker(e.target.value)}
                  onClick={() => setPacker("")} disabled={loading} />
              </div>

              <div style={s.row}>
                <label style={s.lbl}>Machine</label>
                <select style={s.sel} value={machineId} onChange={(e) => handleMachineChange(e.target.value)} disabled={loading}>
                  <option value="0">Choose machine...</option>
                  {filteredMachines.map((m) => (
                    <option key={m.id} value={m.id}>{m.name}</option>
                  ))}
                </select>
                {filteredMachines.length === 0 && (
                  <div style={s.warningMsg}>
                    No machines available. Please check settings.
                  </div>
                )}
              </div>

              {showProcess && (
                <div style={s.row}>
                  <label style={{ ...s.lbl, color: "#f7a24f" }}>Process (select manually)</label>
                  <select style={{ ...s.sel, borderColor: "#f7a24f" }} value={processId}
                    onChange={(e) => handleProcessChange(e.target.value)} disabled={loading}>
                    <option value="">Choose process...</option>
                    {pageData.processes.map((p) => (
                      <option key={p.id} value={p.id}>{p.name}</option>
                    ))}
                  </select>
                </div>
              )}
            </>)}

            {showJobcard && (
              <div style={s.row}>
                <label style={s.lbl}>Jobcard</label>
                <input id="jobcardId" style={s.inp} type="text" value={jobcardId}
                  onChange={(e) => setJobcardId(e.target.value)}
                  onClick={() => setJobcardId("")} placeholder="Scan or enter jobcard" disabled={loading} />
              </div>
            )}

            {showJobcard && (
              <button type="submit" style={s.submitBtn} disabled={loading}>
                {loading ? (
                  <span style={s.loadingContent}>
                    <span style={s.spinner}></span>
                    Processing...
                  </span>
                ) : (
                  "LOGIN →"
                )}
              </button>
            )}
          </form>
        </div>
      </div>
    </div>
  );
}

const s: Record<string, React.CSSProperties> = {
  page: { height: "100vh", display: "flex", flexDirection: "column", background: "#0f0f13", fontFamily: "'DM Sans', 'Segoe UI', sans-serif", color: "#f0ede8", overflow: "hidden", position: "relative" },
  clockContainer: {
    position: "fixed",
    bottom: 20,
    right: 20,
    background: "rgba(0, 0, 0, 0.7)",
    backdropFilter: "blur(10px)",
    borderRadius: 16,
    padding: "12px 20px",
    textAlign: "center",
    zIndex: 1000,
    border: "1px solid rgba(255, 255, 255, 0.1)",
    boxShadow: "0 4px 20px rgba(0, 0, 0, 0.3)",
  },
  clockTime: {
    fontSize: 42,
    fontWeight: 700,
    color: "#f0ede8",
    fontFamily: "'DM Sans', 'Segoe UI', monospace",
    letterSpacing: "2px",
    lineHeight: 1.2,
  },
  clockDate: {
    fontSize: 14,
    color: "#a0a0aa",
    marginTop: 5,
    fontWeight: 500,
  },
  cardHeader: { display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 16 },
  cardTitle: { fontWeight: 700, fontSize: 20, color: "#f0ede8" },
  headerBtns: { display: "flex", alignItems: "center", gap: 8 },
  iconBtn: { background: "#27272f", border: "1px solid #3a3a48", color: "#c9c5be", borderRadius: 7, padding: "6px 14px", fontSize: 16, cursor: "pointer", fontFamily: "inherit" },
  rebootBtn: { background: "#2d1a1a", border: "1px solid #5a2020", color: "#f08080" },
  rebootMsg: { fontSize: 12, color: "#f08080" },
  wrap: { flex: 1, display: "flex", alignItems: "center", justifyContent: "center", padding: "12px 16px" },
  card: { background: "#18181f", border: "1px solid #2a2a35", borderRadius: 16, padding: "28px 32px", width: "100%", maxWidth: 480 },
  cardLabel: { margin: "0 0 14px", fontSize: 11, fontWeight: 700, letterSpacing: "0.12em", color: "#4f6ef7" },
  form: { display: "flex", flexDirection: "column", gap: 16 },
  row: { display: "flex", flexDirection: "column", gap: 6 },
  lbl: { fontSize: 13, fontWeight: 600, letterSpacing: "0.08em", textTransform: "uppercase", color: "#6a6875" },
  inp: { padding: "12px 14px", background: "#0f0f13", border: "1px solid #2a2a35", borderRadius: 8, color: "#f0ede8", fontSize: 16, outline: "none", fontFamily: "inherit", width: "100%", boxSizing: "border-box" },
  sel: { padding: "12px 14px", background: "#0f0f13", border: "1px solid #2a2a35", borderRadius: 8, color: "#f0ede8", fontSize: 16, outline: "none", fontFamily: "inherit", width: "100%", boxSizing: "border-box", appearance: "none" },
  submitBtn: { 
    padding: "14px", 
    marginTop: 8, 
    background: "linear-gradient(135deg, #4f6ef7, #9f6ef7)", 
    border: "none", 
    borderRadius: 10, 
    color: "#fff", 
    fontWeight: 700, 
    fontSize: 16, 
    cursor: "pointer", 
    letterSpacing: "0.05em", 
    fontFamily: "inherit",
    transition: "opacity 0.2s ease",
    position: "relative"
  },
  loadingContent: {
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    gap: "8px"
  },
  spinner: {
    width: "18px",
    height: "18px",
    border: "2px solid rgba(255, 255, 255, 0.3)",
    borderTop: "2px solid #ffffff",
    borderRadius: "50%",
    animation: "spin 0.8s linear infinite",
    display: "inline-block"
  },
  overlay: { position: "fixed", inset: 0, background: "rgba(0,0,0,0.7)", display: "flex", alignItems: "center", justifyContent: "center", zIndex: 999 },
  alertBox: { background: "#18181f", border: "1px solid #3a2a2a", borderRadius: 14, padding: "24px 32px", textAlign: "center", minWidth: 260 },
  alertIcon: { width: 44, height: 44, borderRadius: "50%", background: "#2d1a1a", color: "#f08080", fontSize: 18, fontWeight: 700, display: "flex", alignItems: "center", justifyContent: "center", margin: "0 auto 12px" },
  alertMsg: { margin: "0 0 16px", color: "#c9c5be", fontSize: 14 },
  alertBtn: { background: "#4f6ef7", border: "none", borderRadius: 8, color: "#fff", padding: "8px 28px", fontSize: 13, fontWeight: 600, cursor: "pointer", fontFamily: "inherit" },
  warningMsg: { marginTop: 4, fontSize: 11, color: "#f7a24f", textAlign: "center" as const },
};

const styleSheet = document.createElement("style");
styleSheet.textContent = `
  @keyframes spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
  }
`;
document.head.appendChild(styleSheet);