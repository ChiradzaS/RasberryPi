import { useState, useEffect, useRef } from "react";

// Get API URL from environment variable
const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';

interface SettingsData {
  id: number;
  username: string;
  url: string;
  usbPort: string;
  operatingsys: string;
  ipAddress: string;
  Process: string;
  broker_ip: string;
  server: string;
  protocol: string;
  labelWidth: string;
  labelHeight: string;
  printerName: string;
}

interface Printer {
  name: string;
  description: string;
  status: string;
}

export default function Settings() {
  const [settings, setSettings] = useState<SettingsData | null>(null);
  const [printers, setPrinters] = useState<Printer[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadingPrinters, setLoadingPrinters] = useState(false);
  const [saving, setSaving] = useState(false);
  const [message, setMessage] = useState<{ type: "success" | "error" | "info"; text: string } | null>(null);
  const [localIp, setLocalIp] = useState("");
  const [apiError, setApiError] = useState<string | null>(null);
  const saveIntervalRef = useRef<NodeJS.Timeout | null>(null);

  // Log the API URL on component mount
  useEffect(() => {
    console.log("Using API URL:", API_URL);
    loadAllData();
    
    saveIntervalRef.current = setInterval(() => {
      if (settings) {
        handleAutoSave();
      }
    }, 15000);
    
    return () => {
      if (saveIntervalRef.current) {
        clearInterval(saveIntervalRef.current);
      }
    };
  }, []);

  const loadAllData = async () => {
    setLoading(true);
    setApiError(null);
    await fetchSettings();
    await getLocalIp();
    await fetchPrinters();
    setLoading(false);
  };

  const fetchSettings = async () => {
    try {
      console.log(`Fetching settings from ${API_URL}/api/settings...`);
      const response = await fetch(`${API_URL}/api/settings`);
      console.log("Response status:", response.status);
      
      if (response.status === 404) {
        console.log("No settings found, creating default settings...");
        await createDefaultSettings();
        return;
      }
      
      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }
      
      const data = await response.json();
      console.log("Settings data received:", data);
      
      if (data.error) {
        throw new Error(data.error);
      }
      
      setSettings(data);
    } catch (error: any) {
      console.error("Error fetching settings:", error);
      setApiError(`Failed to load settings: ${error.message}`);
    }
  };

  const createDefaultSettings = async () => {
    try {
      const defaultSettings = {
        username: "admin",
        url: "http://localhost:5000",
        usbPort: "/dev/ttyUSB0",
        operatingsys: "linux",
        ipAddress: localIp,
        Process: "",
        broker_ip: "",
        server: "s1",
        protocol: "http",
        labelWidth: "50",
        labelHeight: "500",
        printerName: "default_printer"
      };
      
      const response = await fetch(`${API_URL}/api/create-settings`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(defaultSettings),
      });
      
      if (response.ok) {
        console.log("Default settings created");
        await fetchSettings();
      } else {
        setApiError("Failed to create default settings");
      }
    } catch (error) {
      console.error("Error creating default settings:", error);
      setApiError("Failed to create default settings");
    }
  };

  const fetchPrinters = async () => {
    setLoadingPrinters(true);
    try {
      console.log(`Fetching printers from ${API_URL}/api/printers...`);
      const response = await fetch(`${API_URL}/api/printers`);
      console.log("Printers response status:", response.status);
      
      if (response.ok) {
        const data = await response.json();
        console.log("Printers data:", data);
        setPrinters(data.printers || []);
      } else {
        console.warn("Failed to fetch printers, using defaults");
        setPrinters([
          { name: "Zebra_GC420d", description: "Zebra GC420d", status: "ready" },
          { name: "Zebra_ZD420", description: "Zebra ZD420", status: "ready" },
        ]);
      }
    } catch (error) {
      console.error("Error fetching printers:", error);
      setPrinters([
        { name: "Zebra_GC420d", description: "Zebra GC420d", status: "ready" },
        { name: "Zebra_ZD420", description: "Zebra ZD420", status: "ready" },
      ]);
    } finally {
      setLoadingPrinters(false);
    }
  };

  const getLocalIp = async () => {
    try {
      console.log(`Fetching local IP from ${API_URL}/api/local-ip...`);
      const response = await fetch(`${API_URL}/api/local-ip`);
      
      if (response.ok) {
        const data = await response.json();
        console.log("Local IP:", data.ip);
        setLocalIp(data.ip);
      }
    } catch (error) {
      console.error("Error getting local IP:", error);
    }
  };

  const resolveServerName = async () => {
    try {
      setMessage({ type: "info", text: "Resolving server..." });
      const response = await fetch(`${API_URL}/api/resolve-server`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
      });
      
      if (response.ok) {
        const data = await response.json();
        if (data.url && data.broker_ip && settings) {
          setSettings({
            ...settings,
            url: data.url,
            broker_ip: data.broker_ip
          });
          setMessage({ type: "success", text: "Server resolved successfully!" });
          setTimeout(() => setMessage(null), 3000);
        }
      } else {
        const error = await response.json();
        setMessage({ type: "error", text: error.error || "Failed to resolve server" });
        setTimeout(() => setMessage(null), 3000);
      }
    } catch (error) {
      console.error("Error resolving server:", error);
      setMessage({ type: "error", text: "Error resolving server" });
      setTimeout(() => setMessage(null), 3000);
    }
  };

  const handleChange = (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) => {
    const { name, value } = e.target;
    if (settings) {
      setSettings({ ...settings, [name]: value });
    }
  };

  const handleAutoSave = async () => {
    if (!settings) return;
    
    try {
      await fetch(`${API_URL}/api/update-settings`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(settings),
      });
    } catch (error) {
      console.error("Auto-save error:", error);
    }
  };

  const handleSave = async () => {
    if (!settings) return;
    
    setSaving(true);
    setMessage(null);
    
    try {
      const response = await fetch(`${API_URL}/api/update-settings`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(settings),
      });
      
      if (response.ok) {
        setMessage({ type: "success", text: "Settings saved successfully!" });
        setTimeout(() => setMessage(null), 3000);
      } else {
        const error = await response.json();
        setMessage({ type: "error", text: error.error || "Failed to save settings" });
      }
    } catch (error) {
      console.error("Save error:", error);
      setMessage({ type: "error", text: "Error saving settings" });
    } finally {
      setSaving(false);
    }
  };

  const handleRefreshPrinters = () => {
    fetchPrinters();
  };

  const handleBack = () => {
    window.location.href = "/";
  };

  // Rest of your component remains the same...
  if (loading) {
    return (
      <div style={s.page}>
        <div style={s.container}>
          <div style={s.card}>
            <div style={s.loading}>Loading settings...</div>
          </div>
        </div>
      </div>
    );
  }

  if (apiError) {
    return (
      <div style={s.page}>
        <div style={s.container}>
          <div style={s.card}>
            <div style={s.errorMsg}>{apiError}</div>
            <button style={s.retryBtn} onClick={loadAllData}>Retry</button>
          </div>
        </div>
      </div>
    );
  }

  if (!settings) {
    return (
      <div style={s.page}>
        <div style={s.container}>
          <div style={s.card}>
            <div style={s.errorMsg}>No settings found. Please check database.</div>
            <button style={s.retryBtn} onClick={loadAllData}>Retry</button>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div style={s.page}>
      <div style={s.container}>
        <div style={s.card}>
          <div style={s.header}>
            <h2 style={s.title}>⚙️ Settings</h2>
            <div style={s.headerBtns}>
              <button style={s.resolveBtn} onClick={resolveServerName} title="Resolve Server">
                🔍 Resolve Server
              </button>
              <button style={s.backBtn} onClick={handleBack}>
                ← Back
              </button>
            </div>
          </div>

          {message && (
            <div style={message.type === "success" ? s.successMsg : s.errorMsg}>
              {message.text}
            </div>
          )}

          <div style={s.form}>
            {/* Connection Settings - 2 column layout */}
            <div style={s.section}>
              <h3 style={s.sectionTitle}>🔌 Connection Settings</h3>
              <div style={s.twoColumnGrid}>
                <div style={s.row}>
                  <label style={s.label}>Admin Username</label>
                  <input
                    type="text"
                    name="username"
                    value={settings.username || ""}
                    onChange={handleChange}
                    style={s.input}
                  />
                </div>
                <div style={s.row}>
                  <label style={s.label}>Domain URL</label>
                  <input
                    type="text"
                    name="url"
                    value={settings.url || ""}
                    onChange={handleChange}
                    style={s.input}
                  />
                </div>
                <div style={s.row}>
                  <label style={s.label}>Scale Port (USB)</label>
                  <input
                    type="text"
                    name="usbPort"
                    value={settings.usbPort || ""}
                    onChange={handleChange}
                    style={s.input}
                    placeholder="/dev/ttyUSB0"
                  />
                </div>
                <div style={s.row}>
                  <label style={s.label}>MQTT Broker IP</label>
                  <input
                    type="text"
                    name="broker_ip"
                    value={settings.broker_ip || ""}
                    onChange={handleChange}
                    style={s.input}
                    placeholder="192.168.1.50"
                  />
                </div>
                <div style={s.row}>
                  <label style={s.label}>Raspberry Pi IP</label>
                  <input
                    type="text"
                    name="ipAddress"
                    value={settings.ipAddress || ""}
                    onChange={handleChange}
                    style={{ ...s.input, background: "#2a2a35" }}
                    readOnly
                  />
                </div>
                <div style={s.row}>
                  <label style={s.label}>Local Server IPV4</label>
                  <input
                    type="text"
                    value={localIp}
                    style={{ ...s.input, background: "#2a2a35" }}
                    readOnly
                  />
                </div>
                <div style={s.row}>
                  <label style={s.label}>Protocol</label>
                  <input
                    type="text"
                    name="protocol"
                    value={settings.protocol || ""}
                    onChange={handleChange}
                    style={s.input}
                    placeholder="http"
                  />
                </div>
                <div style={s.row}>
                  <label style={s.label}>Server Name</label>
                  <input
                    type="text"
                    name="server"
                    value={settings.server || ""}
                    onChange={handleChange}
                    style={s.input}
                    placeholder="s1"
                  />
                </div>
                <div style={s.row}>
                  <label style={s.label}>Operating System</label>
                  <select
                    name="operatingsys"
                    value={settings.operatingsys || ""}
                    onChange={handleChange}
                    style={s.input}
                  >
                    <option value="">Select OS</option>
                    <option value="linux">Linux</option>
                    <option value="windows">Windows</option>
                    <option value="macos">macOS</option>
                  </select>
                </div>
                <div style={s.row}>
                  <label style={s.label}>Process</label>
                  <select
                    name="Process"
                    value={settings.Process || ""}
                    onChange={handleChange}
                    style={s.input}
                  >
                    <option value="">--select process--</option>
                    <option value="machineBagTop">Bagging Top</option>
                    <option value="machineBagBottom">Bagging Down</option>
                    <option value="machineExTop">Extruding Top</option>
                    <option value="machineExBottom">Extruding Down</option>
                  </select>
                </div>
              </div>
            </div>

            {/* Printer Settings - 2 column layout */}
            <div style={s.section}>
              <div style={s.sectionHeader}>
                <h3 style={s.sectionTitle}>🖨️ Printer Settings</h3>
                <button 
                  style={s.refreshBtn} 
                  onClick={handleRefreshPrinters} 
                  disabled={loadingPrinters}
                >
                  🔄 {loadingPrinters ? "Refreshing..." : "Refresh Printers"}
                </button>
              </div>
              <div style={s.twoColumnGrid}>
                <div style={s.row}>
                  <label style={s.label}>Printer Name</label>
                  <select
                    name="printerName"
                    value={settings.printerName || ""}
                    onChange={handleChange}
                    style={s.input}
                  >
                    <option value="">-- select printer --</option>
                    {printers.map((printer) => (
                      <option key={printer.name} value={printer.name}>
                        {printer.name} {printer.status === "ready" ? "✓" : ""}
                      </option>
                    ))}
                  </select>
                  {printers.length === 0 && !loadingPrinters && (
                    <div style={s.warningMsg}>No printers found</div>
                  )}
                </div>
                <div style={s.row}>
                  <label style={s.label}>Label Width (mm)</label>
                  <input
                    type="number"
                    name="labelWidth"
                    value={settings.labelWidth || "50"}
                    onChange={handleChange}
                    style={s.input}
                    placeholder="50"
                  />
                </div>
                <div style={s.row}>
                  <label style={s.label}>Label Height (mm)</label>
                  <input
                    type="number"
                    name="labelHeight"
                    value={settings.labelHeight || "50"}
                    onChange={handleChange}
                    style={s.input}
                    placeholder="50"
                  />
                </div>
              </div>
            </div>

            <button style={s.saveBtn} onClick={handleSave} disabled={saving}>
              {saving ? "Saving..." : "💾 Save Settings"}
            </button>
            
            <div style={s.autoSaveNote}>
              <small>⏱️ Settings are auto-saved every 15 seconds</small>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

const s: Record<string, React.CSSProperties> = {
  page: {
    minHeight: "100vh",
    background: "#0f0f13",
    fontFamily: "system-ui, sans-serif",
    padding: "20px",
  },
  container: {
    maxWidth: 1000,
    margin: "0 auto",
  },
  card: {
    background: "#18181f",
    border: "1px solid #2a2a35",
    borderRadius: 16,
    padding: "24px",
  },
  header: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 24,
    paddingBottom: 16,
    borderBottom: "1px solid #2a2a35",
  },
  headerBtns: { display: "flex", gap: "10px" },
  title: { fontSize: 24, fontWeight: 700, margin: 0, color: "#f0ede8" },
  backBtn: {
    background: "#27272f",
    border: "1px solid #3a3a48",
    color: "#c9c5be",
    borderRadius: 8,
    padding: "8px 16px",
    cursor: "pointer",
    fontSize: 14,
  },
  resolveBtn: {
    background: "#2a2a3a",
    border: "1px solid #4f6ef7",
    color: "#4f6ef7",
    borderRadius: 8,
    padding: "8px 16px",
    cursor: "pointer",
    fontSize: 14,
  },
  retryBtn: {
    background: "#4f6ef7",
    border: "none",
    borderRadius: 8,
    color: "#fff",
    padding: "10px 20px",
    cursor: "pointer",
    marginTop: 16,
  },
  form: { display: "flex", flexDirection: "column" as const, gap: 24 },
  section: {
    background: "#0f0f13",
    borderRadius: 12,
    padding: "16px",
    border: "1px solid #2a2a35",
  },
  sectionHeader: {
    display: "flex",
    justifyContent: "space-between",
    alignItems: "center",
    marginBottom: 16,
  },
  sectionTitle: { fontSize: 16, fontWeight: 600, margin: 0, color: "#4f6ef7" },
  refreshBtn: {
    background: "#27272f",
    border: "1px solid #3a3a48",
    color: "#c9c5be",
    borderRadius: 6,
    padding: "4px 12px",
    fontSize: 12,
    cursor: "pointer",
  },
  twoColumnGrid: {
    display: "grid",
    gridTemplateColumns: "1fr 1fr",
    gap: "16px",
  },
  row: { display: "flex", flexDirection: "column" as const, gap: 6 },
  label: {
    fontSize: 11,
    fontWeight: 600,
    textTransform: "uppercase" as const,
    color: "#6a6875",
  },
  input: {
    padding: "8px 10px",
    background: "#18181f",
    border: "1px solid #2a2a35",
    borderRadius: 6,
    color: "#f0ede8",
    fontSize: 13,
    outline: "none",
  },
  saveBtn: {
    padding: "12px 24px",
    background: "linear-gradient(135deg, #4f6ef7, #9f6ef7)",
    border: "none",
    borderRadius: 10,
    color: "#fff",
    fontWeight: 700,
    cursor: "pointer",
    fontSize: 14,
  },
  loading: { textAlign: "center" as const, padding: "40px", color: "#6a6875" },
  successMsg: {
    background: "#1a3a2a",
    border: "1px solid #2a5a3a",
    borderRadius: 8,
    padding: "10px",
    marginBottom: 20,
    color: "#4ade80",
    textAlign: "center" as const,
    fontSize: 13,
  },
  errorMsg: {
    background: "#3a1a1a",
    border: "1px solid #5a2a2a",
    borderRadius: 8,
    padding: "10px",
    marginBottom: 20,
    color: "#f87171",
    textAlign: "center" as const,
    fontSize: 13,
  },
  warningMsg: {
    marginTop: 4,
    fontSize: 10,
    color: "#f7a24f",
    textAlign: "center" as const,
  },
  autoSaveNote: {
    textAlign: "center" as const,
    marginTop: 16,
    color: "#6a6875",
    fontSize: 11,
  },
};