import { useState, useEffect } from "react";

const COLORS = {
  bg: "#0a0c10",
  surface: "#12161e",
  card: "#181d28",
  border: "#1e2535",
  red: "#ff2d2d",
  orange: "#ff6b2d",
  yellow: "#ffc72d",
  green: "#2dff8c",
  blue: "#2d9cff",
  text: "#e8edf5",
  muted: "#6b7694",
  accent: "#ff2d2d",
};

const pulseStyle = `
  @import url('https://fonts.googleapis.com/css2?family=Rajdhani:wght@500;600;700&family=Inter:wght@300;400;500&display=swap');

  @keyframes pulse-ring {
    0% { transform: scale(0.8); opacity: 1; }
    100% { transform: scale(2.2); opacity: 0; }
  }
  @keyframes blink {
    0%, 100% { opacity: 1; } 50% { opacity: 0.3; }
  }
  @keyframes slide-up {
    from { transform: translateY(20px); opacity: 0; }
    to { transform: translateY(0); opacity: 1; }
  }
  @keyframes radar-sweep {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
  }
  @keyframes count-up {
    from { opacity: 0; transform: scale(0.8); }
    to { opacity: 1; transform: scale(1); }
  }
  @keyframes alert-flash {
    0%, 100% { background: #ff2d2d22; border-color: #ff2d2d; }
    50% { background: #ff2d2d44; border-color: #ff6b6b; }
  }

  .pulse-btn::before {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 50%;
    background: #ff2d2d;
    animation: pulse-ring 1.5s ease-out infinite;
  }
  .pulse-btn::after {
    content: '';
    position: absolute;
    inset: 0;
    border-radius: 50%;
    background: #ff2d2d;
    animation: pulse-ring 1.5s ease-out infinite 0.5s;
  }
  .slide-up { animation: slide-up 0.4s ease forwards; }
  .blink { animation: blink 1.2s ease-in-out infinite; }
  .alert-flash { animation: alert-flash 1.5s ease-in-out infinite; }
`;

const incidents = [
  { id: 1, type: "FIRE", location: "Block 4, Umlazi", risk: 92, time: "2m ago", responders: 3, status: "ACTIVE", color: COLORS.red },
  { id: 2, type: "MEDICAL", location: "KwaMashu Hwy", risk: 74, time: "7m ago", responders: 1, status: "RESPONDING", color: COLORS.orange },
  { id: 3, type: "FLOOD", location: "Phoenix, North", risk: 61, time: "15m ago", responders: 2, status: "MONITORING", color: COLORS.yellow },
  { id: 4, type: "ACCIDENT", location: "N2 Southbound", risk: 88, time: "1m ago", responders: 4, status: "ACTIVE", color: COLORS.red },
];

const screens = ["CITIZEN", "DISPATCH", "RESPONDER"];

function RiskBadge({ score, color }) {
  return (
    <div style={{
      background: color + "22",
      border: `1px solid ${color}`,
      borderRadius: 4,
      padding: "2px 8px",
      fontSize: 11,
      fontFamily: "Rajdhani, sans-serif",
      fontWeight: 700,
      color,
      letterSpacing: 1,
    }}>
      AI RISK {score}%
    </div>
  );
}

function CitizenScreen() {
  const [alertSent, setAlertSent] = useState(false);
  const [selectedType, setSelectedType] = useState(null);

  const types = [
    { label: "FIRE", icon: "🔥", color: COLORS.red },
    { label: "MEDICAL", icon: "🚑", color: COLORS.orange },
    { label: "FLOOD", icon: "🌊", color: COLORS.blue },
    { label: "CRIME", icon: "🚨", color: COLORS.yellow },
  ];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 20, animation: "slide-up 0.4s ease" }}>
      <div style={{ textAlign: "center", padding: "10px 0" }}>
        <div style={{ fontSize: 12, letterSpacing: 3, color: COLORS.muted, fontFamily: "Inter, sans-serif", marginBottom: 4 }}>
          EMERGENCY TYPE
        </div>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
          {types.map(t => (
            <button
              key={t.label}
              onClick={() => setSelectedType(t.label)}
              style={{
                background: selectedType === t.label ? t.color + "33" : COLORS.card,
                border: `1px solid ${selectedType === t.label ? t.color : COLORS.border}`,
                borderRadius: 10,
                padding: "14px 10px",
                cursor: "pointer",
                color: selectedType === t.label ? t.color : COLORS.muted,
                fontFamily: "Rajdhani, sans-serif",
                fontWeight: 700,
                fontSize: 14,
                letterSpacing: 1,
                transition: "all 0.2s",
                display: "flex", alignItems: "center", gap: 8, justifyContent: "center"
              }}
            >
              <span style={{ fontSize: 20 }}>{t.icon}</span>
              {t.label}
            </button>
          ))}
        </div>
      </div>

      {/* SOS Button */}
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 16, padding: "10px 0" }}>
        <div style={{ position: "relative", width: 140, height: 140 }}>
          {!alertSent && (
            <>
              <div style={{
                position: "absolute", inset: 0, borderRadius: "50%",
                background: COLORS.red + "22",
                animation: "pulse-ring 1.5s ease-out infinite"
              }} />
              <div style={{
                position: "absolute", inset: 0, borderRadius: "50%",
                background: COLORS.red + "22",
                animation: "pulse-ring 1.5s ease-out infinite 0.75s"
              }} />
            </>
          )}
          <button
            onClick={() => { if (selectedType) setAlertSent(!alertSent); }}
            style={{
              position: "relative", zIndex: 1,
              width: 140, height: 140, borderRadius: "50%",
              background: alertSent ? COLORS.green + "22" : `radial-gradient(circle at 40% 35%, #ff6060, #cc0000)`,
              border: `3px solid ${alertSent ? COLORS.green : COLORS.red}`,
              cursor: selectedType ? "pointer" : "not-allowed",
              color: alertSent ? COLORS.green : "#fff",
              fontFamily: "Rajdhani, sans-serif",
              fontWeight: 700,
              fontSize: alertSent ? 13 : 22,
              letterSpacing: alertSent ? 2 : 3,
              boxShadow: alertSent ? `0 0 30px ${COLORS.green}44` : `0 0 40px #ff2d2d66`,
              transition: "all 0.3s",
              opacity: selectedType ? 1 : 0.5,
            }}
          >
            {alertSent ? "✓ SENT" : "SOS"}
          </button>
        </div>
        <div style={{ color: COLORS.muted, fontSize: 11, fontFamily: "Inter, sans-serif", letterSpacing: 1 }}>
          {alertSent ? "RESPONDERS NOTIFIED • ETA 4 MIN" : selectedType ? "TAP TO SEND EMERGENCY ALERT" : "SELECT TYPE FIRST"}
        </div>
      </div>

      {alertSent && (
        <div style={{
          background: COLORS.green + "11",
          border: `1px solid ${COLORS.green}`,
          borderRadius: 10,
          padding: 16,
          animation: "slide-up 0.4s ease",
        }}>
          <div style={{ color: COLORS.green, fontFamily: "Rajdhani, sans-serif", fontWeight: 700, fontSize: 14, letterSpacing: 2, marginBottom: 8 }}>
            ✓ ALERT DISPATCHED
          </div>
          <div style={{ color: COLORS.muted, fontSize: 12, fontFamily: "Inter, sans-serif", lineHeight: 1.6 }}>
            📍 GPS coordinates captured<br/>
            🤖 AI risk score: <span style={{ color: COLORS.orange }}>78%</span><br/>
            👥 3 responders assigned<br/>
            🕐 Estimated arrival: <span style={{ color: COLORS.text }}>4 minutes</span>
          </div>
        </div>
      )}
    </div>
  );
}

function DispatchScreen() {
  const [selected, setSelected] = useState(null);

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 8 }}>
        {[
          { label: "ACTIVE", value: 4, color: COLORS.red },
          { label: "UNITS", value: 12, color: COLORS.blue },
          { label: "RESOLVED", value: 27, color: COLORS.green },
        ].map(s => (
          <div key={s.label} style={{
            background: COLORS.card, border: `1px solid ${s.color}44`,
            borderRadius: 8, padding: "10px 6px", textAlign: "center"
          }}>
            <div style={{ fontFamily: "Rajdhani, sans-serif", fontSize: 28, fontWeight: 700, color: s.color, lineHeight: 1 }}>
              {s.value}
            </div>
            <div style={{ fontSize: 9, color: COLORS.muted, letterSpacing: 2, marginTop: 2, fontFamily: "Inter, sans-serif" }}>
              {s.label}
            </div>
          </div>
        ))}
      </div>

      <div style={{ color: COLORS.muted, fontSize: 10, letterSpacing: 2, fontFamily: "Inter, sans-serif", marginTop: 4 }}>
        LIVE INCIDENTS
      </div>

      {incidents.map((inc, i) => (
        <div
          key={inc.id}
          onClick={() => setSelected(selected === inc.id ? null : inc.id)}
          style={{
            background: selected === inc.id ? inc.color + "11" : COLORS.card,
            border: `1px solid ${selected === inc.id ? inc.color : COLORS.border}`,
            borderRadius: 10,
            padding: "12px 14px",
            cursor: "pointer",
            transition: "all 0.2s",
            animation: `slide-up 0.3s ease ${i * 0.08}s both`,
            ...(inc.status === "ACTIVE" ? { animation: `alert-flash 1.5s ease-in-out infinite` } : {}),
          }}
        >
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
            <div>
              <div style={{ fontFamily: "Rajdhani, sans-serif", fontWeight: 700, color: inc.color, fontSize: 15, letterSpacing: 1 }}>
                {inc.type}
              </div>
              <div style={{ color: COLORS.muted, fontSize: 11, fontFamily: "Inter, sans-serif", marginTop: 2 }}>
                📍 {inc.location} • {inc.time}
              </div>
            </div>
            <RiskBadge score={inc.risk} color={inc.color} />
          </div>
          {selected === inc.id && (
            <div style={{ marginTop: 12, paddingTop: 12, borderTop: `1px solid ${COLORS.border}`, display: "flex", gap: 8 }}>
              <button style={{
                flex: 1, background: inc.color + "22", border: `1px solid ${inc.color}`,
                borderRadius: 6, padding: "7px 0", color: inc.color,
                fontFamily: "Rajdhani, sans-serif", fontWeight: 700, fontSize: 12, letterSpacing: 1, cursor: "pointer"
              }}>ASSIGN UNIT</button>
              <button style={{
                flex: 1, background: COLORS.surface, border: `1px solid ${COLORS.border}`,
                borderRadius: 6, padding: "7px 0", color: COLORS.muted,
                fontFamily: "Rajdhani, sans-serif", fontWeight: 700, fontSize: 12, letterSpacing: 1, cursor: "pointer"
              }}>VIEW MAP</button>
            </div>
          )}
        </div>
      ))}
    </div>
  );
}

function ResponderScreen() {
  const [status, setStatus] = useState("STANDBY");
  const statuses = ["STANDBY", "EN ROUTE", "ON SCENE", "COMPLETE"];

  return (
    <div style={{ display: "flex", flexDirection: "column", gap: 16 }}>
      <div style={{
        background: `linear-gradient(135deg, #ff2d2d11, #ff6b2d11)`,
        border: `1px solid ${COLORS.red}`,
        borderRadius: 12,
        padding: 16,
        animation: "alert-flash 2s ease-in-out infinite"
      }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <div style={{ color: COLORS.red, fontFamily: "Rajdhani, sans-serif", fontWeight: 700, fontSize: 18, letterSpacing: 2 }}>
              🔥 FIRE — ACTIVE
            </div>
            <div style={{ color: COLORS.text, fontFamily: "Inter, sans-serif", fontSize: 13, marginTop: 4 }}>
              Block 4, Umlazi Township
            </div>
            <div style={{ color: COLORS.muted, fontSize: 11, marginTop: 2, fontFamily: "Inter, sans-serif" }}>
              Assigned 2 minutes ago
            </div>
          </div>
          <RiskBadge score={92} color={COLORS.red} />
        </div>
      </div>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10 }}>
        {[
          { label: "ETA", value: "4 min", icon: "🕐" },
          { label: "DISTANCE", value: "2.3 km", icon: "📍" },
          { label: "TEMP", value: "~800°C", icon: "🌡️" },
          { label: "RISK", value: "HIGH", icon: "⚠️" },
        ].map(d => (
          <div key={d.label} style={{
            background: COLORS.card, border: `1px solid ${COLORS.border}`,
            borderRadius: 8, padding: 12, textAlign: "center"
          }}>
            <div style={{ fontSize: 18 }}>{d.icon}</div>
            <div style={{ fontFamily: "Rajdhani, sans-serif", fontSize: 16, fontWeight: 700, color: COLORS.text, marginTop: 2 }}>
              {d.value}
            </div>
            <div style={{ fontSize: 9, color: COLORS.muted, letterSpacing: 2, fontFamily: "Inter, sans-serif" }}>
              {d.label}
            </div>
          </div>
        ))}
      </div>

      <div>
        <div style={{ color: COLORS.muted, fontSize: 10, letterSpacing: 2, fontFamily: "Inter, sans-serif", marginBottom: 8 }}>
          UPDATE STATUS
        </div>
        <div style={{ display: "flex", gap: 6 }}>
          {statuses.map(s => (
            <button
              key={s}
              onClick={() => setStatus(s)}
              style={{
                flex: 1, padding: "9px 4px",
                background: status === s ? COLORS.blue + "33" : COLORS.card,
                border: `1px solid ${status === s ? COLORS.blue : COLORS.border}`,
                borderRadius: 6,
                color: status === s ? COLORS.blue : COLORS.muted,
                fontFamily: "Rajdhani, sans-serif",
                fontWeight: 700,
                fontSize: 9,
                letterSpacing: 0.5,
                cursor: "pointer",
                transition: "all 0.2s",
              }}
            >
              {s}
            </button>
          ))}
        </div>
      </div>

      <div style={{ background: COLORS.card, border: `1px solid ${COLORS.border}`, borderRadius: 10, padding: 14 }}>
        <div style={{ color: COLORS.muted, fontSize: 10, letterSpacing: 2, fontFamily: "Inter, sans-serif", marginBottom: 10 }}>
          🤖 AI BRIEFING
        </div>
        {[
          "Structure is 2-storey residential, likely wood-frame",
          "Wind: 18km/h SW — fire spread risk toward block 5",
          "Nearest hydrant: 80m NE on Bhekinhlanhla Rd",
          "2 occupants reported, evacuation unconfirmed",
        ].map((tip, i) => (
          <div key={i} style={{
            color: COLORS.text, fontSize: 12, fontFamily: "Inter, sans-serif",
            padding: "6px 0", borderBottom: i < 3 ? `1px solid ${COLORS.border}` : "none",
            lineHeight: 1.4,
          }}>
            › {tip}
          </div>
        ))}
      </div>
    </div>
  );
}

export default function App() {
  const [screen, setScreen] = useState(0);
  const [time, setTime] = useState(new Date());

  useEffect(() => {
    const t = setInterval(() => setTime(new Date()), 1000);
    return () => clearInterval(t);
  }, []);

  const screenComponents = [<CitizenScreen />, <DispatchScreen />, <ResponderScreen />];
  const icons = ["👤", "🖥️", "🚒"];

  return (
    <div style={{
      minHeight: "100vh",
      background: COLORS.bg,
      display: "flex",
      justifyContent: "center",
      alignItems: "flex-start",
      padding: "20px 16px",
      fontFamily: "Inter, sans-serif",
    }}>
      <style>{pulseStyle}</style>

      {/* Phone Frame */}
      <div style={{
        width: 375,
        background: COLORS.surface,
        borderRadius: 24,
        border: `1px solid ${COLORS.border}`,
        overflow: "hidden",
        boxShadow: "0 30px 80px #000a",
      }}>
        {/* Status Bar */}
        <div style={{
          background: COLORS.bg,
          padding: "10px 20px",
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          borderBottom: `1px solid ${COLORS.border}`,
        }}>
          <div style={{ fontFamily: "Rajdhani, sans-serif", fontWeight: 700, color: COLORS.red, fontSize: 16, letterSpacing: 2 }}>
            ⚡ ERCA
          </div>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <div className="blink" style={{ width: 6, height: 6, borderRadius: "50%", background: COLORS.green }} />
            <span style={{ color: COLORS.muted, fontSize: 11, fontFamily: "Inter, sans-serif" }}>
              {time.toLocaleTimeString("en-ZA", { hour: "2-digit", minute: "2-digit" })}
            </span>
          </div>
        </div>

        {/* Tab Bar */}
        <div style={{
          display: "flex",
          background: COLORS.bg,
          borderBottom: `1px solid ${COLORS.border}`,
        }}>
          {screens.map((s, i) => (
            <button
              key={s}
              onClick={() => setScreen(i)}
              style={{
                flex: 1,
                padding: "10px 0",
                background: "none",
                border: "none",
                borderBottom: `2px solid ${screen === i ? COLORS.red : "transparent"}`,
                color: screen === i ? COLORS.text : COLORS.muted,
                fontFamily: "Rajdhani, sans-serif",
                fontWeight: 700,
                fontSize: 11,
                letterSpacing: 1.5,
                cursor: "pointer",
                transition: "all 0.2s",
              }}
            >
              {icons[i]} {s}
            </button>
          ))}
        </div>

        {/* Screen Content */}
        <div style={{ padding: 16, maxHeight: 600, overflowY: "auto" }}>
          {screenComponents[screen]}
        </div>

        {/* Bottom Bar */}
        <div style={{
          background: COLORS.bg,
          padding: "10px 20px",
          borderTop: `1px solid ${COLORS.border}`,
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
        }}>
          <span style={{ color: COLORS.muted, fontSize: 10, letterSpacing: 1, fontFamily: "Inter, sans-serif" }}>
            🔒 ENCRYPTED
          </span>
          <span style={{ color: COLORS.green, fontSize: 10, fontFamily: "Rajdhani, sans-serif", fontWeight: 700, letterSpacing: 1 }}>
            ● LIVE
          </span>
          <span style={{ color: COLORS.muted, fontSize: 10, fontFamily: "Inter, sans-serif" }}>
            KZN SERVER
          </span>
        </div>
      </div>
    </div>
  );
}
