import { useState, useEffect, useCallback, useRef } from "react";
import { useNavigate } from "react-router-dom";

// ─── Types ────────────────────────────────────────────────────────────────────
const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';


interface JobCardEx {
  sessionData: any;
}

export interface JobCardProduct {
  id: number;
  name: string;
  minWeightPerProduct: number;
  maxWeightPerProduct: number;
  unitPackId: number;
  lableId: number;
  lable_text?: string;
  lableMicron?: string;
  lableWeight?: string;
  lableDate?: string;
}

export interface JobCardItem {
  id: number;
  qnt: number;
  outstanding: number;
}

export interface JobCardData {
  jobcarditems: JobCardItem[];
  product: JobCardProduct[];
  wpProduct: string;
}

export interface PrintPayload {
  jobCardId: number;
  productionId: string;
  productName: string;
  productId: number;
  weight: number;
  stickers: number;
  labelSerial: boolean;
  labelBarcode: boolean;
  printBales: boolean;
  printPackets: boolean;
  unitpack: string;
  unittype: string;
  client: string;
  shift: string;
  username: string;
  packer: string;
  processId: number;
  employeeId: number;
  unitId: number;
  shiftId: number;
  quantity: number;
  barcode?: string;
  rollId?: number;
  machineId?: number;
  lable_text?: string;
  lableMicron?: string;
  lableWeight?: string;
  lableDate?: string;
}

// ─── Toast ────────────────────────────────────────────────────────────────────

type ToastType = "ok" | "error" | "warning" | "info";
interface ToastState { message: string; type: ToastType; id: number }

const TOAST_STYLE: Record<ToastType, React.CSSProperties> = {
  ok:      { background: "#f0faf4", color: "#1a6b3c", border: "0.5px solid #a3d9b8" },
  error:   { background: "#fef2f2", color: "#b91c1c", border: "0.5px solid #fca5a5" },
  warning: { background: "#fffbeb", color: "#92400e", border: "0.5px solid #fcd34d" },
  info:    { background: "#eff6ff", color: "#1e40af", border: "0.5px solid #93c5fd" },
};

function Toast({ toast }: { toast: ToastState }) {
  return (
    <div role="alert" style={{
      position: "fixed", top: 16, left: "50%", transform: "translateX(-50%)",
      borderRadius: 8, padding: ".6rem 1.1rem", fontSize: 13, fontWeight: 500,
      display: "flex", alignItems: "center", gap: 7, zIndex: 9999, whiteSpace: "nowrap",
      boxShadow: "0 2px 12px rgba(0,0,0,.1)",
      ...TOAST_STYLE[toast.type],
    }}>
      {toast.type === "ok" ? "✓" : toast.type === "error" ? "✕" : "⚠"}
      {toast.message}
    </div>
  );
}

// ─── Design tokens ────────────────────────────────────────────────────────────

const T = {
  bg:        "#f5f7fa",
  surface:   "#ffffff",
  border:    "rgba(0,0,0,.09)",
  borderSub: "rgba(0,0,0,.07)",
  text:      "#111827",
  textMuted: "#374151",
  textDim:   "#6b7280",
  blue:      "#185FA5",
  blueBg:    "#eff6ff",
  blueText:  "#1e40af",
  tealBg:    "#f0fdf9",
  tealText:  "#0f766e",
  green:     "#16a34a",
  greenBg:   "#f0fdf4",
  red:       "#b91c1c",
  redBg:     "#fef2f2",
};

// ─── Constants for limits ────────────────────────────────────────────────────
const MAX_PRINT_COUNT = 1;

// ─── Sub-components ───────────────────────────────────────────────────────────

function InfoRow({ label, value, badge }: {
  label: string; value: React.ReactNode; badge?: "green" | "amber" | "red";
}) {
  const badgePalette = {
    green: { background: "#dcfce7", color: "#166534" },
    amber: { background: "#fef9c3", color: "#854d0e" },
    red:   { background: "#fee2e2", color: "#991b1b" },
  };
  const cell: React.CSSProperties = {
    padding: "5px 0", fontSize: 13,
    borderBottom: `0.5px solid ${T.borderSub}`, verticalAlign: "top",
  };
  return (
    <tr>
      <td style={{ ...cell, color: T.textDim, paddingRight: 14, width: "44%" }}>{label}</td>
      <td style={{ ...cell, color: T.textMuted, fontWeight: 500 }}>
        {badge ? (
          <span style={{ ...badgePalette[badge], padding: "2px 9px", borderRadius: 20, fontSize: 11, fontWeight: 500 }}>
            {value}
          </span>
        ) : value}
      </td>
    </tr>
  );
}

function MetricBox({ label, value, unit, accent }: {
  label: string; value: string | number; unit?: string; accent?: "blue" | "green" | "amber";
}) {
  const palette = {
    blue:  { bg: "#eff6ff", border: "#bfdbfe", text: "#1e40af", label: "#3b82f6" },
    green: { bg: "#f0fdf4", border: "#bbf7d0", text: "#166534", label: "#16a34a" },
    amber: { bg: "#fffbeb", border: "#fde68a", text: "#92400e", label: "#d97706" },
  };
  const p = accent ? palette[accent] : null;
  return (
    <div style={{
      flex: 1, background: p ? p.bg : T.bg,
      border: `0.5px solid ${p ? p.border : T.border}`,
      borderRadius: 8, padding: ".625rem .75rem", textAlign: "center",
    }}>
      <div style={{ fontSize: 11, color: p ? p.label : T.textDim, marginBottom: 3, fontWeight: 500 }}>{label}</div>
      <div style={{ fontSize: 16, fontWeight: 600, color: p ? p.text : T.text }}>{value}</div>
      {unit && <div style={{ fontSize: 10, color: p ? p.label : T.textDim }}>{unit}</div>}
    </div>
  );
}

// ─── Scale weight display ─────────────────────────────────────────────────────
function WeightDisplay({ weight, min, max }: { weight: number | null; min: number; max: number }) {
  const hasValue = weight !== null;
  const inRange  = hasValue && weight >= min && weight <= max;
  const above    = hasValue && weight > max;

  const palette = hasValue
    ? inRange
      ? { bg: "#f0fdf4", border: "#bbf7d0", text: "#166534", label: "#16a34a" }
      : above
        ? { bg: "#fef2f2", border: "#fca5a5", text: "#b91c1c", label: "#ef4444" }
        : { bg: "#fffbeb", border: "#fde68a", text: "#92400e", label: "#d97706" }
    : { bg: T.bg, border: T.border, text: T.textDim, label: T.textDim };

  return (
    <div style={{
      background: palette.bg,
      border: `1.5px solid ${palette.border}`,
      borderRadius: 12,
      padding: "1rem",
      textAlign: "center",
      marginBottom: ".875rem",
    }}>
      <div style={{ fontSize: 11, color: palette.label, fontWeight: 500, textTransform: "uppercase", letterSpacing: ".06em", marginBottom: 6 }}>
        ⚖ Scale weight
      </div>
      <div style={{
        fontSize: 56, fontWeight: 600, lineHeight: 1,
        color: palette.text,
        fontVariantNumeric: "tabular-nums",
        letterSpacing: "-1px",
      }}>
        {hasValue ? weight.toFixed(2) : "—"}
      </div>
      <div style={{ fontSize: 12, color: palette.label, marginTop: 4 }}>
        {hasValue
          ? inRange  ? "✓ In range"
          : above    ? "↑ Above max"
          :            "↓ Below min"
          : "Waiting for scale…"}
      </div>
    </div>
  );
}

// ─── Main component ───────────────────────────────────────────────────────────

const SESSION_TIMEOUT_MINUTES = 1;
const SESSION_TIMEOUT_MS = SESSION_TIMEOUT_MINUTES * 60 * 1000;
const PRINTING_TIMEOUT_MS = 4000; // 7 seconds for printing

function JobCardEx({ sessionData }: JobCardEx) {
  const navigate = useNavigate();
  const sessionTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const warningShownRef = useRef(false);
  const printingTimeoutRef = useRef<NodeJS.Timeout | null>(null);

  const [loading, setLoading]           = useState(true);
  const [jobcard, setJobcard]           = useState<JobCardData | null>(null);
  const [process, setProcess]           = useState("");
  const [processId, setProcessId]       = useState(0);
  const [client, setClient]             = useState("");
  const [bagtype, setBagtype]           = useState("");
  const [materialtype, setMaterialtype] = useState("");
  const [unittype, setUnittype]         = useState("");
  const [unitpack, setUnitpack]         = useState("");
  const [colour, setColour]             = useState("");
  const [shift, setShift]               = useState("");
  const [username, setUsername]         = useState("");
  const [packer, setPacker]             = useState("");
  const [userId, setUserId]             = useState(0);
  const [rollId, setRollId]             = useState<number | undefined>();
  const [machineId, setMachineId]       = useState<number | undefined>();
  const [productionId, setProductionId] = useState("");

  // Scale
  const [scaleWeight, setScaleWeight]   = useState<number | null>(null);
  const scaleIntervalRef                = useRef<ReturnType<typeof setInterval> | null>(null);

  const [stickers, setStickers]         = useState(1);
  // User-editable checkbox states - default to true (checked)
  const [showKg, setShowKg]             = useState(true);
  const [showMicron, setShowMicron]     = useState(true);
  const [showDate, setShowDate]         = useState(true);

  const [submitting, setSubmitting]     = useState(false);
  const [isPrinting, setIsPrinting]     = useState(false);
  const [toast, setToast]               = useState<ToastState | null>(null);
  const [clock, setClock]               = useState("");
  const [sessionSec, setSessionSec]     = useState(0);

  const product = jobcard?.product?.[0];
  const jobItem = jobcard?.jobcarditems?.[0];

  // ── Toast auto-dismiss ──
  useEffect(() => {
    if (!toast) return;
    const id = setTimeout(() => setToast(null), 3400);
    return () => clearTimeout(id);
  }, [toast]);

  const showToast = useCallback((message: string, type: ToastType) => {
    setToast({ message, type, id: Date.now() });
  }, []);

  // ── Session timeout handler ─────────────────────────────────────────────────
  const resetSessionTimeout = useCallback(() => {
    if (sessionTimeoutRef.current) {
      clearTimeout(sessionTimeoutRef.current);
    }
    warningShownRef.current = false;
    sessionTimeoutRef.current = setTimeout(() => {
      showToast(`Session timeout after ${SESSION_TIMEOUT_MINUTES} minutes of inactivity. Logging out...`, "warning");
      setTimeout(() => {
        window.location.href = "/";
      }, 3000);
    }, SESSION_TIMEOUT_MS);
  }, [showToast]);

  const handleUserActivity = useCallback(() => {
    resetSessionTimeout();
  }, [resetSessionTimeout]);

  // ── Set up activity listeners ──
  useEffect(() => {
    const events = ['mousedown', 'mousemove', 'keydown', 'scroll', 'click', 'touchstart'];
    events.forEach(event => {
      window.addEventListener(event, handleUserActivity);
    });
    
    resetSessionTimeout();
    
    return () => {
      events.forEach(event => {
        window.removeEventListener(event, handleUserActivity);
      });
      if (sessionTimeoutRef.current) {
        clearTimeout(sessionTimeoutRef.current);
      }
    };
  }, [handleUserActivity, resetSessionTimeout]);

  // ── Show warning at 2 minutes 30 seconds ──
  useEffect(() => {
    if (sessionSec >= 150 && !warningShownRef.current) {
      warningShownRef.current = true;
      showToast(`Session will expire in 30 seconds due to inactivity`, "warning");
    }
  }, [sessionSec, showToast]);

  // Auto-reset printing state after 7 seconds
  const resetPrintingState = useCallback(() => {
    if (printingTimeoutRef.current) {
      clearTimeout(printingTimeoutRef.current);
    }
    printingTimeoutRef.current = setTimeout(() => {
      setIsPrinting(false);
      setSubmitting(false);
    }, PRINTING_TIMEOUT_MS);
  }, []);

  // ── Helper function to extract and set checkbox states from product data ───
  const setCheckboxStatesFromProduct = useCallback((productData: JobCardProduct) => {
    const weightValue = productData.lableWeight !== undefined && productData.lableWeight !== null 
      ? String(productData.lableWeight) 
      : "0";
    const micronValue = productData.lableMicron !== undefined && productData.lableMicron !== null 
      ? String(productData.lableMicron) 
      : "0";
    const dateValue = productData.lableDate !== undefined && productData.lableDate !== null 
      ? String(productData.lableDate) 
      : "0";
    
    setShowKg(weightValue === "0");
    setShowMicron(micronValue === "0");
    setShowDate(dateValue === "0");
    
    console.log("Checkbox states set from product:", {
      showKg: weightValue === "0",
      showMicron: micronValue === "0",
      showDate: dateValue === "0",
    });
  }, []);

  // ── Fetch session + jobcard data ───────────────────────────────────────────
  // useEffect(() => {
  //   const fetchData = async () => {
  //     try {
  //       const sessionRes = await fetch(`${API_URL}/get_session_data`, {
  //         method: "GET", credentials: "include",
  //         headers: { "Content-Type": "application/json" },
  //       });
  //       if (!sessionRes.ok) throw new Error(`HTTP ${sessionRes.status}`);
  //       const sessionData = await sessionRes.json();

  //       if (!sessionData?.productionId) {
  //         alert("No active session. Please login again.");
  //         navigate("/");
  //         return;
  //       }

  //       setProductionId(String(sessionData.productionId));
  //       setUserId(Number(sessionData.userId));
  //       setUsername(sessionData.username || "");
  //       setPacker(sessionData.packer || "");
  //       setShift(String(sessionData.shift || ""));
  //       setRollId(sessionData.rollId ? Number(sessionData.rollId) : undefined);
  //       setMachineId(sessionData.machineId ? Number(sessionData.machineId) : undefined);
  //       setProcessId(Number(sessionData.processId));

  //       const jobcardRes = await fetch(
  //         `${API_URL}/api/jobcard-data?jobcardId=${sessionData.jobcardId}`,
  //         { method: "GET", credentials: "include", headers: { "Content-Type": "application/json" } }
  //       );
  //       if (!jobcardRes.ok) throw new Error("Failed to fetch jobcard");
  //       const jobcardData = await jobcardRes.json();

  //       if (jobcardData.error) { setLoading(false); return; }

  //       setJobcard(jobcardData.jobcard);
  //       setProcess(jobcardData.process || "");
  //       setClient(jobcardData.client || "");
  //       setBagtype(jobcardData.bagtype || "");
  //       setMaterialtype(jobcardData.materialtype || "");
  //       setUnittype(jobcardData.unittype || "");
  //       setUnitpack(jobcardData.unitpack || "");
  //       setColour(jobcardData.colour || "");

  //       if (jobcardData.jobcard?.product?.[0]) {
  //         setCheckboxStatesFromProduct(jobcardData.jobcard.product[0]);
  //       }

  //       setLoading(false);
  //     } catch (err) {
  //       console.error("Fetch error:", err);
  //       alert("Failed to load session data. Please login again.");
  //       setLoading(false);
  //       navigate("/");
  //     }
  //   };
  //   fetchData();
  // }, [navigate, setCheckboxStatesFromProduct]);


  useEffect(() => {
    if (!sessionData?.productionId) {
      navigate("/");
      return;
    }
  
    const fetchData = async () => {
      try {
        setProductionId(String(sessionData.productionId));
        setUserId(Number(sessionData.userId));
        setUsername(sessionData.username || "");
        setPacker(sessionData.packer || "");
        setShift(String(sessionData.shift || ""));
        setRollId(sessionData.rollId != null ? Number(sessionData.rollId) : undefined);
        setMachineId(sessionData.machineId ? Number(sessionData.machineId) : undefined);
        setProcessId(Number(sessionData.processId));
  
        const jobcardResponse = await fetch(
          `${API_URL}/api/jobcard-data?jobcardId=${sessionData.jobcardId}`,
          { method: "GET", credentials: "include", headers: { "Content-Type": "application/json" } }
        );
  
        if (!jobcardResponse.ok) throw new Error(`Jobcard HTTP ${jobcardResponse.status}`);
        const jobcardData = await jobcardResponse.json();
  
        if (jobcardData.error) {
          setLoading(false);
          return;
        }
  
        setJobcard(jobcardData.jobcard);
        setProcess(jobcardData.process || "");
        if (jobcardData.client)       setClient(jobcardData.client);
        if (jobcardData.bagtype)      setBagtype(jobcardData.bagtype);
        if (jobcardData.materialtype) setMaterialtype(jobcardData.materialtype);
        if (jobcardData.unittype)     setUnittype(jobcardData.unittype);
        if (jobcardData.unitpack)     setUnitpack(jobcardData.unitpack);
        if (jobcardData.colour)       setColour(jobcardData.colour);
  
        if (jobcardData.jobcard?.product?.[0]) {
          setCheckboxStatesFromProduct(jobcardData.jobcard.product[0]);
        }
  
      } catch (err) {
        console.error("Fetch error:", err);
        navigate("/");
      } finally {
        setLoading(false);
      }
    };
  
    fetchData();
  }, [navigate, sessionData, setCheckboxStatesFromProduct]);
  // ── Scale polling ──
  useEffect(() => {
    const primaryInterval = setInterval(async () => {
      try {
        const res = await fetch(`${API_URL}/scale`, {
          method: "GET", credentials: "include",
          headers: { "Content-Type": "application/json" },
        });
        if (!res.ok) return;
        const data = await res.json();
        if (data !== null && data !== undefined) {
          const parsed = typeof data === "number" ? data : parseFloat(JSON.stringify(data));
          if (!isNaN(parsed)) setScaleWeight(parsed);
        }
      } catch {
        // Scale unreachable
      }
    }, 1000);

    const refreshInterval = setInterval(async () => {
      try {
        const res = await fetch(`${API_URL}/scale?refresh=refresh`, {
          method: "GET", credentials: "include",
          headers: { "Content-Type": "application/json" },
        });
        if (!res.ok) return;
        const data = await res.json();
        if (data !== null && data !== undefined) {
          const parsed = typeof data === "number" ? data : parseFloat(JSON.stringify(data));
          if (!isNaN(parsed)) setScaleWeight(parsed);
        }
      } catch {
        // Scale unreachable
      }
    }, 100);

    scaleIntervalRef.current = primaryInterval;

    return () => {
      clearInterval(primaryInterval);
      clearInterval(refreshInterval);
    };
  }, []);

  // ── Clock + session timer ──
  useEffect(() => {
    const fmt = () => new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
    setClock(fmt());
    const t1 = setInterval(() => setClock(fmt()), 1000);
    const t2 = setInterval(() => setSessionSec(s => s + 1), 1000);
    return () => { clearInterval(t1); clearInterval(t2); };
  }, []);

  // ── Close production ──
  const handleCloseProduction = useCallback(async () => {
    if (!window.confirm("Close this production session?")) return;
    showToast("Closing production session...", "info");
    
    try {
      await fetch(`${API_URL}/api/close-production`, {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
      });
      showToast("Production session closed successfully", "ok");
      setTimeout(() => {
        window.location.href = "/";
      }, 1500);
    } catch (err) {
      console.error("Close production error:", err);
      showToast("Error closing session. Redirecting anyway...", "error");
      setTimeout(() => {
        window.location.href = "/";
      }, 2000);
    }
  }, [showToast]);

  // ── Submit ──
  const handleSubmit = useCallback(async () => {
    if (!product || !jobItem) return;
    if (scaleWeight === null) {
      showToast("No scale reading — wait for scale to connect.", "warning");
      return;
    }

    setSubmitting(true);
    setIsPrinting(true);
    resetPrintingState();
    resetSessionTimeout();

    const weight = scaleWeight;

    const productionPayload = {
      jobCardId:   jobItem.id,
      productionId,
      processId,
      MachineryId: machineId ?? 22,
      employeeId:  userId,
      shiftId:     31,
      weight,
      productId:   product.id,
      unitId:      product.unitPackId,
      quantity:    stickers,
    };

    console.log("Sending to print:", JSON.stringify(productionPayload, null, 2));

    try {
      const prodRes = await fetch(`${API_URL}/productionitem`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify(productionPayload),
      });
      
      if (!prodRes.ok) throw new Error("production_failed");
      const prodData = await prodRes.json();

      let productNameForLabel = product.name;
      if (product.lable_text && product.lable_text !== "None" && product.lable_text.trim() !== "") {
        productNameForLabel = product.lable_text;
      }

      const printPayload: PrintPayload = {
        jobCardId:   jobItem.id,
        productionId,
        productName: productNameForLabel,
        productId:   product.id,
        weight,
        stickers,
        labelSerial:  showKg,
        labelBarcode: showMicron,
        printBales:   true,
        printPackets: false,
        unitpack,
        unittype,
        client,
        shift,
        username,
        packer,
        processId,
        employeeId:  userId,
        unitId:      product.unitPackId,
        shiftId:     31,
        quantity:    stickers,
        barcode:     prodData.barcode ?? undefined,
        rollId,
        machineId,
        lable_text:  product.lable_text,
        lableMicron: showMicron ? "0" : "1",
        lableWeight: showKg     ? "0" : "1",
        lableDate:   showDate   ? "0" : "1",
      };

      const printRes = await fetch(`${API_URL}/print`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify(printPayload),
      });

      if (printRes.ok) {
        showToast(`Printed ${stickers} label${stickers > 1 ? 's' : ''}`, "ok");
      } else {
        const errorText = await printRes.text();
        console.error("Print response error:", errorText);
        throw new Error("print_failed");
      }
      
    } catch (error) {
      console.error("Error:", error);
      showToast("Failed to save or print — please try again.", "error");
      setIsPrinting(false);
      setSubmitting(false);
      if (printingTimeoutRef.current) {
        clearTimeout(printingTimeoutRef.current);
      }
    }
  }, [scaleWeight, stickers, showKg, showMicron, showDate, jobItem, productionId, processId, product, userId, rollId, machineId, unitpack, unittype, client, shift, username, packer, showToast, resetSessionTimeout, resetPrintingState]);

  // ── Complete production ──
  const handleComplete = useCallback(async () => {
    try {
      const res = await fetch(`${API_URL}/complete`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify({ productionId }),
      });
      if (!res.ok) throw new Error();
      showToast("Production marked as complete.", "ok");
      setTimeout(() => navigate("/"), 1500);
    } catch {
      showToast("Could not complete — please retry.", "error");
    }
  }, [productionId, showToast, navigate]);

  // ── Loading / error states ──
  if (loading) {
    return (
      <div style={{ background: T.bg, minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", color: T.textMuted }}>
        Loading jobcard data…
      </div>
    );
  }

  if (!jobcard || !product || !jobItem) {
    return (
      <div style={{ background: T.bg, minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", color: "#b91c1c" }}>
        Failed to load jobcard data
      </div>
    );
  }

  // ── Style helpers ──
  const card: React.CSSProperties = {
    background: T.surface, border: `0.5px solid ${T.border}`,
    borderRadius: 14, overflow: "hidden",
    boxShadow: "0 1px 4px rgba(0,0,0,.06)",
    display: "flex", flexDirection: "column",
  };
  const cardHeader: React.CSSProperties = {
    padding: ".875rem 1.25rem", borderBottom: `0.5px solid ${T.borderSub}`,
    display: "flex", alignItems: "center", gap: 10,
    background: "#fafafa", flexShrink: 0,
  };
  const cardBody: React.CSSProperties = { padding: "1rem 1.25rem", flex: 1 };
  const divider: React.CSSProperties  = { height: "0.5px", background: T.borderSub, margin: ".875rem 0" };

  const headerIcon = (accent: "blue" | "teal"): React.CSSProperties => ({
    width: 30, height: 30, borderRadius: 8,
    background: accent === "blue" ? T.blueBg : T.tealBg,
    color: accent === "blue" ? T.blueText : T.tealText,
    display: "flex", alignItems: "center", justifyContent: "center", fontSize: 14,
  });
  const chip = (accent: "blue" | "teal"): React.CSSProperties => ({
    fontSize: 11, fontWeight: 500, padding: "3px 10px", borderRadius: 20,
    background: accent === "blue" ? T.blueBg : T.tealBg,
    color: accent === "blue" ? T.blueText : T.tealText,
    marginLeft: "auto",
  });
  const btnAdd: React.CSSProperties = {
    width: "100%", padding: ".95rem 1rem", fontSize: 15, fontWeight: 500,
    background: (submitting || isPrinting) ? T.blueBg : T.blue,
    color: (submitting || isPrinting) ? T.blueText : "#fff",
    border: "none", borderRadius: 10, cursor: (submitting || isPrinting) ? "not-allowed" : "pointer",
    display: "flex", alignItems: "center", justifyContent: "center",
    gap: 8, marginBottom: ".5rem", letterSpacing: ".01em",
  };
  const btnSec: React.CSSProperties = {
    width: "100%", padding: ".7rem 1rem", fontSize: 13, fontWeight: 500,
    background: "transparent", color: T.textMuted,
    border: `0.5px solid ${T.border}`, borderRadius: 8, cursor: "pointer",
    display: "flex", alignItems: "center", justifyContent: "center",
    gap: 7, marginBottom: ".4rem",
  };
  const btnDanger: React.CSSProperties = {
    ...btnSec, color: "#b91c1c", border: "0.5px solid rgba(185,28,28,.25)", marginBottom: 0,
  };
  const opt: React.CSSProperties = {
    display: "flex", alignItems: "center", gap: 5, cursor: "pointer",
    fontSize: 13, color: T.textMuted, userSelect: "none",
  };
  const stepperBtn = (disabled?: boolean): React.CSSProperties => ({
    width: 44, height: 44, border: `0.5px solid ${T.border}`, borderRadius: 10,
    background: disabled ? "#f9fafb" : T.surface,
    color: disabled ? T.textDim : T.text,
    fontSize: 22, fontWeight: 400,
    cursor: disabled ? "not-allowed" : "pointer",
    display: "flex", alignItems: "center", justifyContent: "center",
    flexShrink: 0, userSelect: "none" as const,
  });

  const outstandingBadge = jobItem.qnt <= 0 ? "red" : jobItem.qnt > jobItem.outstanding ? "green" : "amber";
  const sm = String(Math.floor(sessionSec / 60)).padStart(2, "0");
  const ss = String(sessionSec % 60).padStart(2, "0");
  const initials = username.split(" ").map(w => w[0]).join("").slice(0, 2).toUpperCase();

  const remainingSeconds = Math.max(0, SESSION_TIMEOUT_MS / 1000 - sessionSec);
  const remainingMinutes = Math.floor(remainingSeconds / 60);
  const remainingSecs = remainingSeconds % 60;

  const displayProductName = (product.lable_text && product.lable_text !== "None" && product.lable_text.trim() !== "") 
    ? product.lable_text 
    : product.name;

  return (
    <div style={{
      position: "relative",
      display: "grid",
      gridTemplateColumns: "minmax(0,1fr) minmax(0,1.25fr)",
      gap: "1rem",
      width: "100%",
      minHeight: "100vh",
      padding: "1.25rem",
      boxSizing: "border-box",
      background: T.bg,
      fontFamily: "var(--font-sans, system-ui)",
    }}>
      {toast && <Toast toast={toast} />}

      {/* ── Left: job card ── */}
      <div style={card}>
        <div style={cardHeader}>
          <div style={headerIcon("blue")}>📋</div>
          <span style={{ fontSize: 13, fontWeight: 500, color: T.text }}>Job card</span>
          <span style={chip("blue")}>{process}</span>
        </div>
        <div style={cardBody}>
          <div style={{ fontSize: 17, fontWeight: 700, color: T.text, marginBottom: ".5rem", lineHeight: 1.3 }}>
            {displayProductName}
          </div>

          {process && (
            <div style={{
              fontSize: 13, fontWeight: 700, color: T.blue,
              textTransform: "uppercase", letterSpacing: ".06em", marginBottom: "1rem",
            }}>
              {process}
            </div>
          )}

          <table style={{ width: "100%", borderCollapse: "collapse" }}>
            <tbody>
              <InfoRow label="Job ID"   value={jobItem.id} />
              <InfoRow label="Customer" value={client} />
              <InfoRow label="Bag type" value={bagtype} />
              <InfoRow label="Material" value={materialtype} />
              <InfoRow label="Colour"   value={colour} />
              <InfoRow label="Pack"     value={`${unitpack} ${unittype}`} />
              {jobItem.qnt > 0 && <InfoRow label="Quantity" value={jobItem.qnt} />}
              {jobItem.outstanding > 0 && (
                <InfoRow label="Outstanding" value={jobItem.outstanding} badge={outstandingBadge} />
              )}
            </tbody>
          </table>

          <div style={divider} />

          {process === "Extruding" ? (
            <div style={{ display: "flex", gap: 8 }}>
              <MetricBox label="Roll weight" value={jobItem.qnt} unit="kg" accent="blue" />
            </div>
          ) : (
            <div style={{ display: "flex", gap: 8 }}>
              <MetricBox label="Min weight" value={product.minWeightPerProduct} unit="kg" accent="green" />
              <MetricBox label="Max weight" value={product.maxWeightPerProduct} unit="kg" accent="amber" />
              <MetricBox label="Pack"       value={unitpack} unit="units" accent="blue" />
            </div>
          )}

          <div style={divider} />
          <div style={{ display: "flex", gap: "1.5rem", fontSize: 12, color: T.textDim }}>
            <span>Shift <strong style={{ color: T.textMuted }}>{shift}</strong></span>
            {machineId && <span>Machine <strong style={{ color: T.textMuted }}>M-{machineId}</strong></span>}
          </div>
        </div>
      </div>

      {/* ── Right: production entry ── */}
      <div style={card}>
        <div style={cardHeader}>
          <div style={headerIcon("teal")}>📦</div>
          <span style={{ fontSize: 13, fontWeight: 500, color: T.text }}>Add production</span>
          <span style={{ marginLeft: "auto", fontSize: 12, color: T.textDim, fontVariantNumeric: "tabular-nums" }}>{clock}</span>
        </div>
        <div style={cardBody}>
          <WeightDisplay
            weight={scaleWeight}
            min={product.minWeightPerProduct}
            max={product.maxWeightPerProduct}
          />

          {/* Session timeout indicator */}
          <div style={{
            background: remainingSeconds < 30 ? T.redBg : T.blueBg,
            padding: "6px 12px",
            borderRadius: 8,
            marginBottom: "12px",
            textAlign: "center",
            fontSize: 11,
            color: remainingSeconds < 30 ? T.red : T.blueText,
          }}>
            ⏱️ Session timeout in: {remainingMinutes}:{remainingSecs < 10 ? `0${remainingSecs}` : remainingSecs}
          </div>

          <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: ".875rem" }}>
            <span style={{ fontSize: 11, color: T.textDim, fontWeight: 500, textTransform: "uppercase", letterSpacing: ".06em", flex: 1 }}>
              Print count (Max {MAX_PRINT_COUNT})
            </span>
            <button
              style={stepperBtn(stickers <= 1)}
              onClick={() => setStickers(s => Math.max(1, s - 1))}
              disabled={stickers <= 1}
            >−</button>
            <span style={{
              minWidth: 44, textAlign: "center",
              fontSize: 28, fontWeight: 600, color: T.text,
              fontVariantNumeric: "tabular-nums",
            }}>
              {stickers}
            </span>
            <button
              style={stepperBtn(stickers >= MAX_PRINT_COUNT)}
              onClick={() => {
                if (stickers >= MAX_PRINT_COUNT) {
                  showToast(`Maximum ${MAX_PRINT_COUNT} stickers allowed`, "warning");
                } else {
                  setStickers(s => Math.min(MAX_PRINT_COUNT, s + 1));
                }
              }}
              disabled={stickers >= MAX_PRINT_COUNT}
            >+</button>
          </div>

          <div style={divider} />

          {/* Label options - User can change these */}
          <div style={{ display: "flex", alignItems: "center", gap: 20, marginBottom: ".875rem", flexWrap: "wrap" }}>
            <span style={{ fontSize: 11, color: T.textDim, textTransform: "uppercase", letterSpacing: ".05em", fontWeight: 500 }}>
              Label
            </span>
            <label style={opt}>
              <input type="checkbox" checked={showKg} onChange={e => setShowKg(e.target.checked)} />
              Weight (Kg)
            </label>
            <label style={opt}>
              <input type="checkbox" checked={showMicron} onChange={e => setShowMicron(e.target.checked)} />
              Micron
            </label>
            <label style={opt}>
              <input type="checkbox" checked={showDate} onChange={e => setShowDate(e.target.checked)} />
              Date
            </label>
          </div>

          <div style={divider} />

          <button style={btnAdd} onClick={handleSubmit} disabled={submitting || isPrinting}>
            {(submitting || isPrinting) ? (
              <>
                <LoadingSpinner size={18} color={isPrinting ? T.blueText : "#fff"} />
                {isPrinting ? " Printing..." : " Saving..."}
              </>
            ) : (
              "+ Add product & print label"
            )}
          </button>
          <button style={btnSec} onClick={handleComplete}>
            ✓ Mark production complete
          </button>
          <button style={btnDanger} onClick={handleCloseProduction}>
            ✕ Close production
          </button>

          <div style={{
            display: "flex", justifyContent: "space-between", alignItems: "center",
            marginTop: "1rem", paddingTop: ".875rem",
            borderTop: `0.5px solid ${T.borderSub}`,
          }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <div style={{
                width: 28, height: 28, borderRadius: "50%",
                background: T.blueBg, color: T.blueText,
                fontSize: 11, fontWeight: 500,
                display: "flex", alignItems: "center", justifyContent: "center",
              }}>
                {initials}
              </div>
              <div>
                <div style={{ fontSize: 12, fontWeight: 500, color: T.textMuted }}>{username} {packer}</div>
                <div style={{ fontSize: 11, color: T.textDim }}>Shift: {shift}</div>
              </div>
            </div>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 11, color: T.textDim }}>Session</div>
              <div style={{ fontSize: 12, fontWeight: 500, color: T.textMuted, fontVariantNumeric: "tabular-nums" }}>{sm}:{ss}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

// Add LoadingSpinner component
function LoadingSpinner({ size = 24, color = "#fff" }: { size?: number; color?: string }) {
  return (
    <div style={{
      display: "inline-block",
      width: size,
      height: size,
      border: `2px solid ${color}`,
      borderTopColor: "transparent",
      borderRadius: "50%",
      animation: "spin 0.8s linear infinite",
    }} />
  );
}

// Add spinner animation
const spinnerStyle = document.createElement("style");
spinnerStyle.textContent = `
  @keyframes spin {
    to { transform: rotate(360deg); }
  }
`;
document.head.appendChild(spinnerStyle);

export default JobCardEx;