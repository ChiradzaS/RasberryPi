import { useState, useEffect, useCallback, useRef } from "react";
import { useNavigate } from "react-router-dom";

// ─── Types ────────────────────────────────────────────────────────────────────
interface JobCard {
  sessionData: any;
}

export interface JobCardProduct {
  id: number;
  name: string;
  minWeightPerProduct: number;
  maxWeightPerProduct: number;
  unitPackId: number;
  lableId: number;
  barcode: number;
  lable_text?: string;
  lableMicron?: string;
  lableWeight?: string;
  lableDate?: string;
}

export interface SessionData {
  productionId: string;
  userId: number;
  username: string;
  packer: string;
  shift: string;
  rollId: number;
  machineId: number;
  processId: number;
  jobcardId: string;
}

interface JobCardProps {
  sessionData: SessionData;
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


const API_URL = process.env.REACT_APP_API_URL || 'http://localhost:5000';


const TOAST_STYLE: Record<ToastType, React.CSSProperties> = {
  ok:      { background: "#f0faf4", color: "#1a6b3c", border: "0.5px solid #a3d9b8" },
  error:   { background: "#fef2f2", color: "#b91c1c", border: "0.5px solid #fca5a5" },
  warning: { background: "#fffbeb", color: "#92400e", border: "0.5px solid #fcd34d" },
  info:    { background: "#eff6ff", color: "#1e40af", border: "0.5px solid #93c5fd" },
};

function Toast({ toast }: { toast: ToastState }) {
  return (
    <div role="alert" style={{
      position: "fixed", top: 24, left: "50%", transform: "translateX(-50%)",
      borderRadius: 12, padding: ".9rem 1.5rem", fontSize: 15, fontWeight: 500,
      display: "flex", alignItems: "center", gap: 10, zIndex: 9999, whiteSpace: "nowrap",
      boxShadow: "0 4px 16px rgba(0,0,0,.15)",
      ...TOAST_STYLE[toast.type],
    }}>
      {toast.type === "ok" ? "✓" : toast.type === "error" ? "✕" : "⚠"}
      {toast.message}
    </div>
  );
}

// ─── Design tokens (increased sizes) ─────────────────────────────────────────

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
  redBorder: "#fca5a5",
};

// ─── Sub-components (increased sizes) ────────────────────────────────────────

function InfoRow({ label, value, badge }: {
  label: string; value: React.ReactNode; badge?: "green" | "amber" | "red";
}) {
  const badgePalette = {
    green: { background: "#dcfce7", color: "#166534" },
    amber: { background: "#fef9c3", color: "#854d0e" },
    red:   { background: "#fee2e2", color: "#991b1b" },
  };
  const cell: React.CSSProperties = {
    padding: "8px 0", fontSize: 15,
    borderBottom: `0.5px solid ${T.borderSub}`, verticalAlign: "top",
  };
  return (
    <tr>
      <td style={{ ...cell, color: T.textDim, paddingRight: 18, width: "44%" }}>{label}</td>
      <td style={{ ...cell, color: T.textMuted, fontWeight: 500 }}>
        {badge ? (
          <span style={{ ...badgePalette[badge], padding: "4px 12px", borderRadius: 24, fontSize: 13, fontWeight: 500 }}>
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
      flex: 1,
      background: p ? p.bg : T.bg,
      border: `1px solid ${p ? p.border : T.border}`,
      borderRadius: 12, padding: ".875rem 1rem", textAlign: "center",
    }}>
      <div style={{ fontSize: 13, color: p ? p.label : T.textDim, marginBottom: 5, fontWeight: 600 }}>{label}</div>
      <div style={{ fontSize: 20, fontWeight: 700, color: p ? p.text : T.text }}>{value}</div>
      {unit && <div style={{ fontSize: 12, color: p ? p.label : T.textDim, marginTop: 2 }}>{unit}</div>}
    </div>
  );
}

// ─── Demarcation divider ──────────────────────────────────────────────────────

function Demarcation() {
  return (
    <div style={{
      display: "flex",
      alignItems: "center",
      gap: 12,
      margin: "1.25rem 0",
    }}>
      <div style={{ flex: 1, height: "1px", background: "rgba(0,0,0,.10)" }} />
      <div style={{
        fontSize: 11,
        fontWeight: 700,
        letterSpacing: ".1em",
        textTransform: "uppercase",
        color: T.textDim,
        padding: "4px 12px",
        border: "1px solid rgba(0,0,0,.08)",
        borderRadius: 24,
        background: "#f9fafb",
        whiteSpace: "nowrap",
      }}>
        Packages
      </div>
      <div style={{ flex: 1, height: "1px", background: "rgba(0,0,0,.10)" }} />
    </div>
  );
}

// ─── Loading Spinner Component ────────────────────────────────────────────────

function LoadingSpinner({ size = 24, color = "#fff" }: { size?: number; color?: string }) {
  return (
    <div style={{
      display: "inline-block",
      width: size,
      height: size,
      border: `3px solid ${color}`,
      borderTopColor: "transparent",
      borderRadius: "50%",
      animation: "spin 0.8s linear infinite",
    }} />
  );
}

// Add keyframes to document
const spinnerStyle = document.createElement("style");
spinnerStyle.textContent = `
  @keyframes spin {
    to { transform: rotate(360deg); }
  }
`;
document.head.appendChild(spinnerStyle);

// ─── Main component ───────────────────────────────────────────────────────────

const SESSION_TIMEOUT_MINUTES = 1;
const SESSION_TIMEOUT_MS = SESSION_TIMEOUT_MINUTES * 60 * 1000;
const PRINTING_TIMEOUT_MS = 3000; // 7 seconds for printing

function  JobCard({ sessionData }: JobCard) {
  const navigate = useNavigate();
  const sessionTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const warningShownRef = useRef(false);
  const printingTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const [isEditingPacker, setIsEditingPacker] = useState(false);
  const [tempPacker, setTempPacker] = useState("");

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
  const [stickers, setStickers]         = useState(1);
  const [packetStickers, setPacketStickers] = useState(1);
  const [submitting, setSubmitting]     = useState(false);
  const [isPrinting, setIsPrinting]     = useState(false);
  const [isPrintingPacket, setIsPrintingPacket] = useState(false);
  const [toast, setToast]               = useState<ToastState | null>(null);
  const [clock, setClock]               = useState("");
  const [sessionSec, setSessionSec]     = useState(0);
  const [lableText, setLableText] = useState<string>("");
  const [showWeight, setShowWeight] = useState<boolean>(true);
  const [showDate, setShowDate] = useState<boolean>(true);
  const [showMicron, setShowMicron] = useState<boolean>(true);
  const product = jobcard?.product?.[0];
  const jobItem = jobcard?.jobcarditems?.[0];

  // Clear printing timeout on unmount
  useEffect(() => {
    return () => {
      if (printingTimeoutRef.current) {
        clearTimeout(printingTimeoutRef.current);
      }
    };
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
  }, []);

  const handleUserActivity = useCallback(() => {
    resetSessionTimeout();
  }, [resetSessionTimeout]);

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

  useEffect(() => {
    if (sessionSec >= 150 && !warningShownRef.current) {
      warningShownRef.current = true;
      showToast(`Session will expire in 30 seconds due to inactivity`, "warning");
    }
  }, [sessionSec]);

  // ── Helper function to extract product data from jobcard ───────────────────
  const extractProductData = (jobcardData: any) => {
    if (!jobcardData) return;
    
    let productData = null;
    
    if (jobcardData.product && jobcardData.product.length > 0) {
      productData = jobcardData.product[0];
    } else if (jobcardData.jobcard?.product && jobcardData.jobcard.product.length > 0) {
      productData = jobcardData.jobcard.product[0];
    }
    
    if (productData) {
      console.log("Extracted product data:", productData);
      
      setLableText(productData.lable_text || "");
      
      const weight = productData.lableWeight !== undefined && productData.lableWeight !== null 
        ? String(productData.lableWeight) 
        : "0";
      const date = productData.lableDate !== undefined && productData.lableDate !== null 
        ? String(productData.lableDate) 
        : "0";
      const micron = productData.lableMicron !== undefined && productData.lableMicron !== null 
        ? String(productData.lableMicron) 
        : "0";
      
      setShowWeight(weight === "0" || !weight);
      setShowDate(date === "0" || !date);
      setShowMicron(micron === "0" || !micron);
      
      if (productData.customerId) setClient(String(productData.customerId));
      if (productData.bagType) setBagtype(String(productData.bagType));
      if (productData.materialTypeId) setMaterialtype(String(productData.materialTypeId));
      if (productData.unitTypeId) setUnittype(String(productData.unitTypeId));
      if (productData.unitPackId) setUnitpack(String(productData.unitPackId));
      if (productData.color) setColour(String(productData.color));
      
      const updatedJobcard: JobCardData = {
        jobcarditems: jobcardData.jobcarditems || [],
        product: [productData],
        wpProduct: jobcardData.wpProduct || ""
      };
      setJobcard(updatedJobcard);
    }
  };

  useEffect(() => {
    if (!sessionData?.productionId) {
      navigate("/");
      return;
    }
  
    const fetchData = async () => {
      try {
        interface ProductionType {
          productionId: string;
          processId: number;
          packer: string;
          shift: string;
          rollId: number;
          machineId: number;
          user_id: number;
          username: string;
          jobcard: any;
          client?: string;
          bagtype?: string;
          materialtype?: string;
          unittype?: string;
          unitpack?: string;
          colour?: string;
          process?: string;
          created_at?: string;
        }
  
        const userId = sessionData.userId;
        const jobcardId = sessionData.jobcardId;
        const machineId = sessionData.machineId;
  
        const loadProductionData = (production: ProductionType, sessionData: SessionData, userId: number, jobcardId: string, machineId: number) => {
          // ...unchanged...
        };
  
        try {
          const productionCheckResponse = await fetch(`${API_URL}/api/check-production`, {
            method: "POST",
            credentials: "include",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ userId, jobcardId, machineId })
          });
  
          if (productionCheckResponse.ok) {
            const productionData = await productionCheckResponse.json();
            if (productionData.exists && productionData.productions?.length > 0) {
              loadProductionData(productionData.productions[0], sessionData, userId, jobcardId, machineId);
              return;
            }
          }
        } catch (err) {
          console.error("Production check failed:", err);
        }
  
        // fallback: populate from sessionData directly, then fetch jobcard
        setProductionId(String(sessionData.productionId));
        setUserId(Number(sessionData.userId));
        setUsername(sessionData.username || "");
        setPacker(sessionData.packer || "");
        setShift(String(sessionData.shift || ""));
        setRollId(sessionData.rollId != null ? Number(sessionData.rollId) : undefined);
        setMachineId(sessionData.machineId ? Number(sessionData.machineId) : undefined);
        setProcessId(Number(sessionData.processId));
  
        try {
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
  
          extractProductData(jobcardData.jobcard);
  
          setProcess(jobcardData.process || "");
          if (jobcardData.client) setClient(jobcardData.client);
          if (jobcardData.bagtype) setBagtype(jobcardData.bagtype);
          if (jobcardData.materialtype) setMaterialtype(jobcardData.materialtype);
          if (jobcardData.unittype) setUnittype(jobcardData.unittype);
          if (jobcardData.unitpack) setUnitpack(jobcardData.unitpack);
          if (jobcardData.colour) setColour(jobcardData.colour);
  
        } catch (err) {
          console.error("Jobcard fetch failed:", err);
        }
  
      } catch (err) {
        console.error("Unexpected error:", err);
        navigate("/");
      } finally {
        setLoading(false);
      }
    };
  
    fetchData();
  }, [navigate, sessionData]);

  useEffect(() => {
    const fmt = () => new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit", second: "2-digit" });
    setClock(fmt());
    const t1 = setInterval(() => setClock(fmt()), 1000);
    const t2 = setInterval(() => setSessionSec(s => s + 1), 1000);
    return () => { clearInterval(t1); clearInterval(t2); };
  }, []);

  useEffect(() => {
    if (!toast) return;
    const id = setTimeout(() => setToast(null), 3400);
    return () => clearTimeout(id);
  }, [toast]);

  const showToast = useCallback((message: string, type: ToastType) => {
    setToast({ message, type, id: Date.now() });
  }, []);

  // Auto-reset printing state after 7 seconds
  const resetPrintingState = useCallback(() => {
    if (printingTimeoutRef.current) {
      clearTimeout(printingTimeoutRef.current);
    }
    printingTimeoutRef.current = setTimeout(() => {
      setIsPrinting(false);
      setIsPrintingPacket(false);
      setSubmitting(false);
    }, PRINTING_TIMEOUT_MS);
  }, []);

  const handleCloseProduction = useCallback(async () => {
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

  // Handle packer edit
  const handlePackerClick = () => {
    setTempPacker(packer);
    setIsEditingPacker(true);
  };

  const handlePackerSave = async () => {
    if (tempPacker.trim()) {
      setPacker(tempPacker);
      setIsEditingPacker(false);
      
      // Optionally save to backend
      try {
        await fetch(`${API_URL}/api/update-packer`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          credentials: "include",
          body: JSON.stringify({ packer: tempPacker, productionId }),
        });
        showToast("Packer name updated", "ok");
      } catch (error) {
        console.error("Failed to save packer:", error);
      }
    } else {
      setIsEditingPacker(false);
    }
  };

  const handlePackerKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handlePackerSave();
    } else if (e.key === 'Escape') {
      setIsEditingPacker(false);
    }
  };

  // Helper function to get combined packer/username
  const getCombinedPacker = useCallback(() => {
    if (packer && packer !== "None" && packer.trim() !== "") {
      return `${packer}/${username}`;
    }
    return username;
  }, [packer, username]);

const handleSubmit = useCallback(async () => {
  if (!product || !jobItem) return;
  
  setSubmitting(true);
  setIsPrinting(true);
  resetPrintingState();
  resetSessionTimeout();

  // Simple process ID mapping - use numbers, not strings
  let correctProcessId = Number(processId);
  const processNameLower = process?.toLowerCase() || '';
  
  if (processNameLower.includes('extruding')) {
    correctProcessId = 23;
  } else if (processNameLower.includes('bagging')) {
    correctProcessId = 24;
  } else if (processNameLower.includes('printing')) {
    correctProcessId = 48;
  }

  const payload = {
    quantity: stickers,
    weight: 187,
    jobCardId: jobItem.id,
    productionId: productionId,
    processId: correctProcessId,
    MachineryId: machineId,
    employeeId: userId,
    shiftId: 31,
    productId: product.id,
    unitId: product.unitPackId,
    wpProduct: jobcard?.wpProduct || '',
    weightState: '',
    rollId: rollId,
    process: process,
    bagtype: bagtype,
    materialtype: materialtype,
    unittype: unittype,
    colour: colour,
    unitpack: unitpack,
    client: client,
    username: username,
    packer: packer,
    shift: shift,
    jobcard: jobcard,
    barcode: product.barcode || ''  // ← ADD BARCODE HERE
  };

  try {
    const response = await fetch(`${API_URL}/api_productionitem`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      credentials: "include",
      body: JSON.stringify(payload),
    });
    
    if (!response.ok) throw new Error("production_failed");
    const result = await response.json();
    
    if (result.success) {
      showToast(`Successfully printed ${stickers} label${stickers > 1 ? 's' : ''}`, "ok");
      
      // ─── AFTER SUCCESS, PRINT PACKET LABEL(S) ─────────────────────────────────
      try {
        // Prepare product name - remove micron if unchecked
        let productNameForLabel = product.name;
        if (lableText && lableText !== "None" && lableText.trim() !== "") {
          productNameForLabel = lableText;
        }
        
        // Remove micron info if showMicron is false
        if (!showMicron && productNameForLabel) {
          productNameForLabel = productNameForLabel
            .replace(/\s*x\s*\d+\s*mic/gi, '')
            .replace(/\s+\d+\s*mic/gi, '')
            .replace(/x\d+mic/gi, '')
            .replace(/\d+mic/gi, '')
            .trim()
            .replace(/\s+/g, ' ');
        }
        
        // Combine packer with operator/username
        const combinedPacker = getCombinedPacker();
        
        // Build unitpack with colour
        let packagingInfo = unitpack;
        if (colour && colour !== "None") {
          packagingInfo += ` ${colour}`;
        }
        
        // Get current date and time
        const now = new Date();
        const dateString = showDate ? now.toLocaleDateString('en-GB', {
          day: '2-digit',
          month: '2-digit',
          year: 'numeric'
        }) : '';
        
        const timeString = now.toLocaleTimeString('en-GB', {
          hour: '2-digit',
          minute: '2-digit'
        });
        
        // Only include weight if showWeight is true AND weight exists
        let weightValue = '';
        if (showWeight && product.lableWeight && product.lableWeight !== "0" && product.lableWeight !== "null") {
          weightValue = product.lableWeight;
        }
        
        // Only include micron if showMicron is true
        let micronValue = '';
        if (showMicron && product.lableMicron && product.lableMicron !== "0" && product.lableMicron !== "null") {
          micronValue = product.lableMicron;
        }
        
        // Build checkbox values string (only show checked ones)
        const checkboxValues = [];
        if (showWeight) checkboxValues.push("Weight");
        if (showDate) checkboxValues.push("Date");
        if (showMicron) checkboxValues.push("Micron");
        const checkboxString = checkboxValues.join(", ");
        
        // Create packet label payload - USE THE STICKER COUNT FROM THE STEPPER
        const packetPayload = {
          copies: stickers,  // Use the sticker count from the stepper!
          label: {
            product_name: productNameForLabel,
            packer: combinedPacker,
            packaging: packagingInfo,
            unitpack: unitpack,
            unittype: unittype,
            colour: colour,
            weight: weightValue,
            weight_enabled: showWeight,
            date: dateString,
            date_enabled: showDate,
            micron: micronValue,
            micron_enabled: showMicron,
            checkbox_options: checkboxString,
            date_time: `${dateString} ${timeString}`.trim(),
            shift: shift,
            print_count: stickers,  // Send the print count for reference
            barcode: product.barcode || ''  // ← ADD BARCODE HERE TOO
          }
        };
        
        console.log("Auto-printing packet label(s) with payload:", JSON.stringify(packetPayload, null, 2));
        console.log(`Printing ${stickers} packet label(s) as set in print count`);
        
        // Send packet label print request (will print as many copies as specified)
        const packetResponse = await fetch(`${API_URL}/print_pack_label`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          credentials: "include",
          body: JSON.stringify(packetPayload),
        });
        
        if (packetResponse.ok) {
          const packetResult = await packetResponse.json();
          if (packetResult.success) {
            showToast(`Production saved + ${stickers} packet label(s) printed`, "ok");
          } else {
            showToast(`Production saved but packet label failed: ${packetResult.error}`, "warning");
          }
        } else {
          console.log("Packet label print skipped or failed");
        }
        
      } catch (packetError) {
        console.error("Error printing packet label:", packetError);
      }
      
    } else {
      showToast(result.error || "Failed to save production", "error");
    }
    
  } catch (error) {
    console.error("Error:", error);
    showToast(error instanceof Error ? error.message : "Failed to save or print — please try again.", "error");
    setIsPrinting(false);
    setSubmitting(false);
    if (printingTimeoutRef.current) {
      clearTimeout(printingTimeoutRef.current);
    }
  }
}, [stickers, jobItem, productionId, processId, product, userId, rollId, machineId, unitpack, unittype, client, shift, username, packer, process, bagtype, materialtype, colour, jobcard, lableText, showWeight, showDate, showMicron, showToast, resetSessionTimeout, resetPrintingState, getCombinedPacker]);
  // ── Print packet sticker ──────────────────────────────────────────────────────
  const handlePrintPacketSticker = useCallback(async () => {
    if (!product) return;
    
    console.log("🖨️ === PRINT PACKET STICKER CALLED ===");
    console.log("Product:", product.name);
    console.log("Packet stickers count:", packetStickers);
    console.log("Packer:", packer);
    console.log("Username:", username);
    console.log("Unit type:", unittype);
    console.log("Shift:", shift);
    console.log("Show Weight:", showWeight);
    console.log("Show Date:", showDate);
    console.log("Show Micron:", showMicron);
    
    setIsPrintingPacket(true);
    resetPrintingState();
    resetSessionTimeout();

    try {
      let productNameForLabel = product.name;
      if (lableText && lableText !== "None" && lableText.trim() !== "") {
        productNameForLabel = lableText;
        console.log("Using custom label text:", productNameForLabel);
      }
      
      // Remove micron info if showMicron is false
      if (!showMicron && productNameForLabel) {
        productNameForLabel = productNameForLabel
          .replace(/\s*x\s*\d+\s*mic/gi, '')
          .replace(/\s+\d+\s*mic/gi, '')
          .replace(/x\d+mic/gi, '')
          .replace(/\d+mic/gi, '')
          .trim()
          .replace(/\s+/g, ' ');
      }
      
      // Combine packer with username
      const combinedPacker = getCombinedPacker();
      
      // Build unitpack with colour
      let packagingInfo = unittype;
      if (colour && colour !== "None") {
        packagingInfo += ` ${colour}`;
      }
      
      // Get current date and time
      const now = new Date();
      const dateString = showDate ? now.toLocaleDateString('en-GB', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric'
      }) : '';
      
      const timeString = now.toLocaleTimeString('en-GB', {
        hour: '2-digit',
        minute: '2-digit'
      });
      
      // Only include weight if showWeight is true AND weight exists
      let weightValue = '';
      if (showWeight && product.lableWeight && product.lableWeight !== "0" && product.lableWeight !== "null") {
        weightValue = product.lableWeight;
      }
      
      // Only include micron if showMicron is true
      let micronValue = '';
      if (showMicron && product.lableMicron && product.lableMicron !== "0" && product.lableMicron !== "null") {
        micronValue = product.lableMicron;
      }
      
      // Build checkbox values string
      const checkboxValues = [];
      if (showWeight) checkboxValues.push("Weight");
      if (showDate) checkboxValues.push("Date");
      if (showMicron) checkboxValues.push("Micron");
      const checkboxString = checkboxValues.join(", ");

      const printPayload = {
        copies: packetStickers,
        label: {
          product_name: productNameForLabel,
          packer: combinedPacker,
          packaging: packagingInfo,
          unitpack: unitpack,
          colour: colour,
          weight: weightValue,
          weight_enabled: showWeight,
          date: dateString,
          date_enabled: showDate,
          micron: micronValue,
          micron_enabled: showMicron,
          checkbox_options: checkboxString,
          date_time: `${dateString} ${timeString}`.trim(),
          shift: shift,
          print_count: packetStickers
        }
      };

      console.log("Sending payload:", JSON.stringify(printPayload, null, 2));

      const printRes = await fetch(`${API_URL}/print_packet_label`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        credentials: "include",
        body: JSON.stringify(printPayload),
      });

      console.log("Response status:", printRes.status);

      if (!printRes.ok) {
        const errorText = await printRes.text();
        console.error("Print response error:", errorText);
        throw new Error(`Print HTTP ${printRes.status}: ${errorText}`);
      }

      const printResult = await printRes.json();
      console.log("Print result:", printResult);

      if (printResult.success && printResult.printed > 0) {
        showToast(`Printed ${printResult.printed} packet sticker${printResult.printed > 1 ? 's' : ''}`, "ok");
      } else {
        const errorMsg = printResult.error || "Print failed";
        throw new Error(errorMsg);
      }
      
    } catch (error) {
      console.error("Error printing packet sticker:", error);
      showToast(error instanceof Error ? error.message : "Failed to print packet sticker — please try again.", "error");
    } finally {
      setIsPrintingPacket(false);
    }
  }, [packetStickers, product, packer, username, unittype, unitpack, colour, shift, showWeight, showDate, showMicron, lableText, resetSessionTimeout, showToast, resetPrintingState, getCombinedPacker]);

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

  if (loading) {
    return (
      <div style={{ background: T.bg, minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", color: T.textMuted, fontSize: 18 }}>
        Loading jobcard data…
      </div>
    );
  }

  if (!jobcard || !product || !jobItem) {
    return (
      <div style={{ background: T.bg, minHeight: "100vh", display: "flex", alignItems: "center", justifyContent: "center", color: "#b91c1c", fontSize: 18 }}>
        Failed to load jobcard data
      </div>
    );
  }

  const card: React.CSSProperties = {
    background: T.surface, border: `1px solid ${T.border}`,
    borderRadius: 20, overflow: "hidden",
    boxShadow: "0 2px 8px rgba(0,0,0,.08)",
    display: "flex", flexDirection: "column",
  };
  const cardHeader: React.CSSProperties = {
    padding: "1.125rem 1.5rem", borderBottom: `1px solid ${T.borderSub}`,
    display: "flex", alignItems: "center", gap: 12,
    background: "#fafafa", flexShrink: 0,
  };
  const cardBody: React.CSSProperties = { padding: "1.5rem 1.75rem", flex: 1 };
  const divider: React.CSSProperties  = { height: "1px", background: T.borderSub, margin: "1.25rem 0" };

  const headerIcon = (accent: "blue" | "teal"): React.CSSProperties => ({
    width: 40, height: 40, borderRadius: 10,
    background: accent === "blue" ? T.blueBg : T.tealBg,
    color: accent === "blue" ? T.blueText : T.tealText,
    display: "flex", alignItems: "center", justifyContent: "center", fontSize: 18,
  });
  const chip = (accent: "blue" | "teal"): React.CSSProperties => ({
    fontSize: 13, fontWeight: 600, padding: "5px 14px", borderRadius: 24,
    background: accent === "blue" ? T.blueBg : T.tealBg,
    color: accent === "blue" ? T.blueText : T.tealText,
    marginLeft: "auto",
  });
  const btnAdd: React.CSSProperties = {
    width: "100%", padding: "1.125rem 1.25rem", fontSize: 17, fontWeight: 600,
    background: (submitting || isPrinting) ? T.blueBg : T.blue,
    color: (submitting || isPrinting) ? T.blueText : "#fff",
    border: "none", borderRadius: 14, cursor: (submitting || isPrinting) ? "not-allowed" : "pointer",
    display: "flex", alignItems: "center", justifyContent: "center",
    gap: 10, marginBottom: ".75rem", letterSpacing: ".01em",
  };
  const btnPacket: React.CSSProperties = {
    width: "100%", padding: "1.125rem 1.25rem", fontSize: 17, fontWeight: 600,
    background: (isPrintingPacket) ? T.greenBg : T.green,
    color: (isPrintingPacket) ? T.textMuted : "#fff",
    border: "none", borderRadius: 14, cursor: (isPrintingPacket) ? "not-allowed" : "pointer",
    display: "flex", alignItems: "center", justifyContent: "center",
    gap: 10, marginBottom: ".75rem", letterSpacing: ".01em",
  };
  const btnSec: React.CSSProperties = {
    width: "100%", padding: ".875rem 1.25rem", fontSize: 14, fontWeight: 500,
    background: "transparent", color: T.textMuted,
    border: `1px solid ${T.border}`, borderRadius: 12, cursor: "pointer",
    display: "flex", alignItems: "center", justifyContent: "center",
    gap: 8, marginBottom: ".5rem",
  };
  const btnDanger: React.CSSProperties = {
    ...btnSec, color: "#b91c1c", border: "1px solid rgba(185,28,28,.3)", marginBottom: 0,
  };
  const opt: React.CSSProperties = {
    display: "flex", alignItems: "center", gap: 8, cursor: "pointer",
    fontSize: 15, color: T.textMuted, userSelect: "none",
  };
  const stepperBtn = (disabled?: boolean): React.CSSProperties => ({
    width: 64, height: 64,
    border: `1px solid ${T.border}`,
    borderRadius: 14,
    background: disabled ? "#f9fafb" : T.surface,
    color: disabled ? T.textDim : T.text,
    fontSize: 32, fontWeight: 400,
    cursor: disabled ? "not-allowed" : "pointer",
    display: "flex", alignItems: "center", justifyContent: "center",
    flexShrink: 0, userSelect: "none" as const,
  });
  const smallStepperBtn = (disabled?: boolean): React.CSSProperties => ({
    width: 44, height: 44,
    border: `1px solid ${T.border}`,
    borderRadius: 10,
    background: disabled ? "#f9fafb" : T.surface,
    color: disabled ? T.textDim : T.text,
    fontSize: 24, fontWeight: 400,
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

  const displayProductName = (lableText && lableText !== "None" && lableText.trim() !== "") 
    ? lableText 
    : product.name;

  return (
    <div style={{
      position: "relative",
      display: "grid",
      gridTemplateColumns: "minmax(0,1fr) minmax(0,1.25fr)",
      gap: "1.5rem",
      width: "100%",
      minHeight: "100vh",
      padding: "1.75rem",
      boxSizing: "border-box",
      background: T.bg,
      fontFamily: "var(--font-sans, system-ui)",
    }}>
      {toast && <Toast toast={toast} />}

      {/* ── Left: job card ───────────────────────────────────────────────── */}
      <div style={card}>
        <div style={cardHeader}>
          <div style={headerIcon("blue")}>📋</div>
          <span style={{ fontSize: 16, fontWeight: 600, color: T.text }}>Job card</span>
          <span style={chip("blue")}>{process}</span>
        </div>
        <div style={cardBody}>
          <div style={{ fontSize: 22, fontWeight: 700, color: T.text, marginBottom: ".75rem", lineHeight: 1.3 }}>
            {displayProductName}
          </div>

          {process && (
            <div style={{ fontSize: 15, fontWeight: 700, color: T.blue, textTransform: "uppercase", letterSpacing: ".08em", marginBottom: "1.25rem" }}>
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
              {jobItem.qnt > 0 && <InfoRow label="Quantity"    value={jobItem.qnt} />}
              {jobItem.outstanding > 0 && <InfoRow label="Outstanding" value={jobItem.outstanding} badge={outstandingBadge} />}
            </tbody>
          </table>

          <div style={divider} />

          {process === "Extruding" ? (
            <div style={{ display: "flex", gap: 12 }}>
              <MetricBox label="Roll weight" value={jobItem.qnt} unit="kg" accent="blue" />
            </div>
          ) : (
            <div style={{ display: "flex", gap: 12 }}>
              <MetricBox label="Min weight" value={product.minWeightPerProduct} unit="kg" accent="green" />
              <MetricBox label="Max weight" value={product.maxWeightPerProduct} unit="kg" accent="amber" />
              <MetricBox label="Pack"       value={unitpack} unit="units" accent="blue" />
            </div>
          )}

          <div style={divider} />
          <div style={{ display: "flex", gap: "2rem", fontSize: 14, color: T.textDim }}>
            <span>Shift <strong style={{ color: T.textMuted }}>{shift}</strong></span>
            {machineId && <span>Machine <strong style={{ color: T.textMuted }}>M-{machineId}</strong></span>}
          </div>
        </div>
      </div>

      {/* ── Right: production entry ──────────────────────────────────────── */}
      <div style={card}>
        <div style={cardHeader}>
          <div style={headerIcon("teal")}>📦</div>
          <span style={{ fontSize: 16, fontWeight: 600, color: T.text }}>Add production</span>
          <span style={{ marginLeft: "auto", fontSize: 15, color: T.textDim, fontVariantNumeric: "tabular-nums", fontWeight: 500 }}>{clock}</span>
        </div>
        <div style={cardBody}>
          {/* Print count stepper for main production */}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14, marginBottom: "1.5rem" }}>
            <span style={{ fontSize: 13, color: T.textDim, fontWeight: 600, textTransform: "uppercase", letterSpacing: ".08em" }}>Print count</span>
            <div style={{ display: "flex", alignItems: "center", gap: 24 }}>
              <button style={stepperBtn(stickers <= 1)} onClick={() => setStickers(s => Math.max(1, s - 1))} disabled={stickers <= 1} aria-label="Decrease">−</button>
              <span style={{ minWidth: 100, textAlign: "center", fontSize: 80, fontWeight: 700, color: T.text, fontVariantNumeric: "tabular-nums", lineHeight: 1 }}>
                {stickers}
              </span>
              <button style={stepperBtn(stickers >= 100)} onClick={() => setStickers(s => Math.min(100, s + 1))} disabled={stickers >= 100} aria-label="Increase">+</button>
            </div>
          </div>

          {/* Session timeout indicator */}
          <div style={{
            background: remainingSeconds < 30 ? T.redBg : T.blueBg,
            padding: "10px 16px",
            borderRadius: 12,
            marginBottom: "16px",
            textAlign: "center",
            fontSize: 13,
            fontWeight: 500,
            color: remainingSeconds < 30 ? T.red : T.blueText,
          }}>
            ⏱️ Session timeout in: {remainingMinutes}:{remainingSecs < 10 ? `0${remainingSecs}` : remainingSecs}
          </div>

          <div style={divider} />

          {/* Label options - User can change these */}
          <div style={{ display: "flex", alignItems: "center", gap: 24, marginBottom: "1.25rem", flexWrap: "wrap" }}>
            <span style={{ fontSize: 13, color: T.textDim, textTransform: "uppercase", letterSpacing: ".06em", fontWeight: 600 }}>Label</span>
            <label style={opt}>
              <input 
                type="checkbox" 
                checked={showWeight} 
                onChange={(e) => setShowWeight(e.target.checked)}
                style={{ width: 18, height: 18, accentColor: T.blue }} 
              />
              Weight
            </label>
            <label style={opt}>
              <input 
                type="checkbox" 
                checked={showDate} 
                onChange={(e) => setShowDate(e.target.checked)}
                style={{ width: 18, height: 18, accentColor: T.blue }} 
              />
              Date
            </label>
            <label style={opt}>
              <input 
                type="checkbox" 
                checked={showMicron} 
                onChange={(e) => setShowMicron(e.target.checked)}
                style={{ width: 18, height: 18, accentColor: T.blue }} 
              />
              Micron
            </label>
          </div>

          {/* ── Packages demarcation ── */}
          <Demarcation />

          <button style={btnAdd} onClick={handleSubmit} disabled={submitting || isPrinting}>
            {(submitting || isPrinting) ? (
              <>
                <LoadingSpinner size={22} color={isPrinting ? T.blueText : T.blue} />
                {isPrinting ? " Printing..." : " Saving..."}
              </>
            ) : (
              "+ Add product & print label"
            )}
          </button>

          {/* Packet sticker button with number input */}
          <div style={{ marginBottom: ".75rem" }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12, marginBottom: 12 }}>
              <span style={{ fontSize: 13, color: T.textDim, fontWeight: 600 }}>Packet stickers:</span>
              <div style={{ display: "flex", alignItems: "center", gap: 12, marginLeft: "auto" }}>
                <button 
                  style={smallStepperBtn(packetStickers <= 1)} 
                  onClick={() => setPacketStickers(s => Math.max(1, s - 1))} 
                  disabled={packetStickers <= 1}
                >
                  −
                </button>
                <input
                  type="number"
                  value={packetStickers}
                  onChange={(e) => {
                    const val = parseInt(e.target.value);
                    if (!isNaN(val) && val >= 1 && val <= 100) {
                      setPacketStickers(val);
                    }
                  }}
                  min={1}
                  max={100}
                  style={{
                    width: 80,
                    textAlign: "center",
                    fontSize: 18,
                    fontWeight: 600,
                    padding: "8px 12px",
                    border: `1px solid ${T.border}`,
                    borderRadius: 10,
                    background: T.surface,
                  }}
                />
                <button 
                  style={smallStepperBtn(packetStickers >= 100)} 
                  onClick={() => setPacketStickers(s => Math.min(100, s + 1))} 
                  disabled={packetStickers >= 100}
                >
                  +
                </button>
              </div>
            </div>
            <button 
              style={btnPacket} 
              onClick={() => {
                console.log("🔘 Packet print button clicked!");
                handlePrintPacketSticker();
              }} 
              disabled={isPrintingPacket}
            >
              {(isPrintingPacket) ? (
                <>
                  <LoadingSpinner size={22} color="#fff" />
                  Printing packet sticker...
                </>
              ) : (
                `🖨 Print ${packetStickers} packet sticker${packetStickers > 1 ? 's' : ''}`
              )}
            </button>
          </div>

          <button style={btnDanger} onClick={handleCloseProduction}>
            ✕ Close production
          </button>

          {/* Footer with editable packer */}
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginTop: "1.5rem", paddingTop: "1.25rem", borderTop: `1px solid ${T.borderSub}` }}>
            <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
              <div style={{ width: 36, height: 36, borderRadius: "50%", background: T.blueBg, color: T.blueText, fontSize: 13, fontWeight: 600, display: "flex", alignItems: "center", justifyContent: "center" }}>
                {initials}
              </div>
              <div>
                <div style={{ fontSize: 14, fontWeight: 600, color: T.textMuted }}>
                  {username}
                </div>
                <div style={{ fontSize: 13, color: T.textDim, display: "flex", alignItems: "center", gap: 8 }}>
                  <span>Packer:</span>
                  {isEditingPacker ? (
                    <input
                      type="text"
                      value={tempPacker}
                      onChange={(e) => setTempPacker(e.target.value)}
                      onBlur={handlePackerSave}
                      onKeyDown={handlePackerKeyPress}
                      autoFocus
                      style={{
                        fontSize: 13,
                        padding: "2px 8px",
                        borderRadius: 6,
                        border: `1px solid ${T.blue}`,
                        background: T.surface,
                        color: T.textMuted,
                        width: 120,
                      }}
                    />
                  ) : (
                    <span 
                      onClick={handlePackerClick}
                      style={{ 
                        cursor: "pointer", 
                        padding: "2px 8px", 
                        borderRadius: 6,
                        background: T.blueBg,
                        color: T.blueText,
                        fontWeight: 600,
                      }}
                    >
                      {packer || "None"} ✎
                    </span>
                  )}
                </div>
              </div>
            </div>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontSize: 13, color: T.textDim }}>Session</div>
              <div style={{ fontSize: 15, fontWeight: 600, color: T.textMuted, fontVariantNumeric: "tabular-nums" }}>{sm}:{ss}</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default JobCard;