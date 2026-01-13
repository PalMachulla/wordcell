"use client";

import { useState, useEffect, useRef } from "react";
import { assessmentApi, AssessmentResult, AssessmentStatus, AssessmentType, ProgressEvent } from "@/lib/api";

type AppState = "form" | "progress" | "results";

interface LogEntry {
  timestamp: string;
  type: "info" | "tool" | "url" | "analysis" | "complete" | "error" | "phase-start" | "phase-end";
  message: string;
  detail?: string;
  phase?: "init" | "research" | "analysis" | "complete";
}

interface AssessmentListItem {
  assessment_id: string;
  company_name: string;
  assessment_type?: AssessmentType;
  status: string;
  overall_score: number | null;
  overall_maturity_level: string | null;
  timestamp: string;
}

export default function Home() {
  const [appState, setAppState] = useState<AppState>("form");
  const [isLoading, setIsLoading] = useState(false);
  const [assessmentId, setAssessmentId] = useState<string | null>(null);
  const [status, setStatus] = useState<AssessmentStatus | null>(null);
  const [result, setResult] = useState<AssessmentResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [companyName, setCompanyName] = useState("");
  const [companyWebsite, setCompanyWebsite] = useState("");
  const [industry, setIndustry] = useState("");
  const [assessmentType, setAssessmentType] = useState<AssessmentType>("ai_readiness");
  const [logs, setLogs] = useState<LogEntry[]>([]);
  const [expandedDimension, setExpandedDimension] = useState<string | null>(null);
  const [previousAssessments, setPreviousAssessments] = useState<AssessmentListItem[]>([]);
  const [showDropdown, setShowDropdown] = useState(false);
  const [collapsedPhases, setCollapsedPhases] = useState<Set<string>>(new Set());
  const [currentPhase, setCurrentPhase] = useState<string | null>(null);
  const [startTime, setStartTime] = useState<number | null>(null);
  const [elapsedTime, setElapsedTime] = useState<number>(0);

  const logContainerRef = useRef<HTMLDivElement>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);
  const eventSourceRef = useRef<EventSource | null>(null);
  const currentPhaseRef = useRef<string | null>(null);

  const addLog = (type: LogEntry["type"], message: string, detail?: string, phase?: LogEntry["phase"]) => {
    const now = new Date();
    const timestamp = now.toLocaleTimeString("en-US", { hour12: false, hour: "2-digit", minute: "2-digit", second: "2-digit" });
    setLogs(prev => [...prev, { timestamp, type, message, detail, phase }]);
  };

  const togglePhaseCollapse = (phase: string) => {
    setCollapsedPhases(prev => {
      const newSet = new Set(prev);
      if (newSet.has(phase)) {
        newSet.delete(phase);
      } else {
        newSet.add(phase);
      }
      return newSet;
    });
  };

  // Load previous assessments on mount
  useEffect(() => {
    const loadPreviousAssessments = async () => {
      try {
        const assessments = await assessmentApi.listAssessments();
        setPreviousAssessments(assessments.filter((a: AssessmentListItem) => a.status === "completed"));
      } catch (err) {
        console.error("Failed to load previous assessments:", err);
      }
    };
    loadPreviousAssessments();
  }, []);

  // Close dropdown when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setShowDropdown(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  // Auto-scroll log container
  useEffect(() => {
    if (logContainerRef.current) {
      logContainerRef.current.scrollTop = logContainerRef.current.scrollHeight;
    }
  }, [logs]);

  // Elapsed time tracker
  useEffect(() => {
    if (appState === "progress" && startTime) {
      const interval = setInterval(() => {
        setElapsedTime(Math.floor((Date.now() - startTime) / 1000));
      }, 1000);
      return () => clearInterval(interval);
    } else {
      setElapsedTime(0);
    }
  }, [appState, startTime]);

  // Cleanup SSE on unmount
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
    };
  }, []);

  // Keep ref in sync with state for use in callbacks
  useEffect(() => {
    currentPhaseRef.current = currentPhase;
  }, [currentPhase]);

  useEffect(() => {
    if (!assessmentId || appState !== "progress") return;

    // Connect to SSE stream for real-time progress events
    console.log("Connecting to SSE stream for assessment:", assessmentId);
    const eventSource = assessmentApi.streamProgress(
      assessmentId,
      (event: ProgressEvent) => {
        console.log("SSE event received:", event.type, event.message);
        const phase = currentPhaseRef.current;
        // Map SSE event types to log entries
        switch (event.type) {
          case 'info':
            addLog("info", event.message, event.detail, phase as LogEntry["phase"]);
            break;
          case 'phase':
            // Start new phase - determine which phase based on message
            const isAnalysisPhase = event.message.toLowerCase().includes("dimension") ||
                                    event.message.toLowerCase().includes("scoring");
            const newPhase = isAnalysisPhase ? "analysis" : "research";

            // Collapse previous phase
            if (phase === "init") {
              setCollapsedPhases(prev => new Set([...prev, "init"]));
            } else if (phase === "research" && isAnalysisPhase) {
              setCollapsedPhases(prev => new Set([...prev, "research"]));
            }
            setCurrentPhase(newPhase);
            currentPhaseRef.current = newPhase;
            addLog("phase-start", event.message, event.detail, newPhase);
            break;
          case 'tool':
            addLog("tool", event.message, event.detail, "research");
            break;
          case 'tool_done':
            addLog("url", event.message, event.detail, "research");
            break;
          case 'analysis':
            // Check if we need to switch to analysis phase
            if (phase !== "analysis") {
              setCollapsedPhases(prev => new Set([...prev, "research"]));
              setCurrentPhase("analysis");
              currentPhaseRef.current = "analysis";
              addLog("phase-start", "Dimension Scoring", undefined, "analysis");
            }
            addLog("analysis", event.message, event.detail, "analysis");
            break;
          case 'score':
            addLog("info", event.message, event.detail, "analysis");
            break;
          case 'complete':
            setCollapsedPhases(prev => new Set([...prev, "analysis"]));
            setCurrentPhase("complete");
            currentPhaseRef.current = "complete";
            addLog("complete", event.message, event.detail, "complete");
            break;
          case 'error':
            addLog("error", event.message, event.detail);
            setError("Assessment failed. Please try again.");
            break;
          case 'done':
            // SSE stream is done, fetch results
            if (event.status === 'completed') {
              assessmentApi.getAssessmentResults(assessmentId).then(resultsData => {
                setResult(resultsData);
                setAppState("results");
                setStartTime(null);
                // Reload previous assessments list
                assessmentApi.listAssessments().then(assessments => {
                  setPreviousAssessments(assessments.filter((a: AssessmentListItem) => a.status === "completed"));
                });
              });
            }
            break;
        }
      },
      (error: Error) => {
        console.error("SSE error:", error);
      }
    );

    eventSourceRef.current = eventSource;

    // Also poll status for progress bar updates
    const pollInterval = setInterval(async () => {
      try {
        const statusData = await assessmentApi.getAssessmentStatus(assessmentId);
        setStatus(statusData);
      } catch (err) {
        console.error("Error polling status:", err);
      }
    }, 2000);

    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
        eventSourceRef.current = null;
      }
      clearInterval(pollInterval);
    };
  }, [assessmentId, appState]);

  const handleStartAssessment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!companyName.trim()) return;

    // Digital Presence requires website
    if (assessmentType === "digital_presence" && !companyWebsite.trim()) {
      setError("Website URL is required for Digital Presence assessments");
      return;
    }

    setIsLoading(true);
    setError(null);
    setLogs([]);
    setCollapsedPhases(new Set());
    setCurrentPhase("init");

    const typeLabel = assessmentType === "digital_presence" ? "Digital Presence" : "AI Readiness";
    addLog("phase-start", "Initialization", undefined, "init");
    addLog("info", `Starting ${typeLabel} assessment`, `Target: ${companyName}`, "init");
    addLog("info", "Initializing LangGraph ReAct agent...", undefined, "init");

    try {
      const response = await assessmentApi.startAssessment({
        company_name: companyName,
        company_website: companyWebsite || undefined,
        industry: industry || undefined,
        assessment_type: assessmentType,
      });
      setAssessmentId(response.assessment_id);
      addLog("info", "Assessment created", `ID: ${response.assessment_id.slice(0, 8)}...`);
      setStartTime(Date.now());
      setAppState("progress");
    } catch (err: any) {
      addLog("error", "Failed to start", err.response?.data?.detail || "Check API keys");
      setError(err.response?.data?.detail || "Failed to start assessment. Check your API keys in backend/.env");
    } finally {
      setIsLoading(false);
    }
  };

  const handleNewAssessment = () => {
    setAppState("form");
    setAssessmentId(null);
    setStatus(null);
    setResult(null);
    setError(null);
    setCompanyName("");
    setCompanyWebsite("");
    setIndustry("");
    setAssessmentType("ai_readiness");
    setLogs([]);
    setExpandedDimension(null);
    setCollapsedPhases(new Set());
    setCurrentPhase(null);
  };

  const handleLoadAssessment = async (id: string) => {
    setShowDropdown(false);
    setError(null);
    setLogs([]);

    addLog("info", "Loading assessment", `ID: ${id.slice(0, 8)}...`);

    try {
      const resultsData = await assessmentApi.getAssessmentResults(id);
      setResult(resultsData);
      setAssessmentId(id);
      setCompanyName(resultsData.company_name);
      setAppState("results");
      addLog("complete", "Assessment loaded", resultsData.company_name);
    } catch (err: any) {
      setError(err.response?.data?.detail || "Failed to load assessment");
      addLog("error", "Failed to load assessment");
    }
  };

  const getLogIcon = (type: LogEntry["type"]) => {
    switch (type) {
      case "info": return "[*]";
      case "tool": return "[>]";
      case "url": return "[~]";
      case "analysis": return "[#]";
      case "complete": return "[+]";
      case "error": return "[!]";
      case "phase-start": return "[=]";
      case "phase-end": return "[v]";
    }
  };

  const getLogColor = (type: LogEntry["type"]) => {
    switch (type) {
      case "info": return "text-[#a3a3a3]";
      case "tool": return "text-[#10b981]";
      case "url": return "text-[#525252]";
      case "analysis": return "text-[#10b981]";
      case "complete": return "text-[#10b981]";
      case "error": return "text-[#ef4444]";
      case "phase-start": return "text-[#6366f1]";
      case "phase-end": return "text-[#10b981]";
    }
  };

  // Group logs by phase for collapsible display
  const groupLogsByPhase = () => {
    const groups: { phase: string; logs: LogEntry[]; isCollapsed: boolean; isActive: boolean }[] = [];
    let currentGroup: { phase: string; logs: LogEntry[] } | null = null;

    logs.forEach(log => {
      if (log.type === "phase-start" && log.phase) {
        if (currentGroup) {
          groups.push({
            ...currentGroup,
            isCollapsed: collapsedPhases.has(currentGroup.phase),
            isActive: currentPhase === currentGroup.phase
          });
        }
        currentGroup = { phase: log.phase, logs: [log] };
      } else if (currentGroup) {
        currentGroup.logs.push(log);
      } else {
        // No phase yet, create default group
        currentGroup = { phase: "init", logs: [log] };
      }
    });

    if (currentGroup) {
      groups.push({
        ...currentGroup,
        isCollapsed: collapsedPhases.has(currentGroup.phase),
        isActive: currentPhase === currentGroup.phase
      });
    }

    return groups;
  };

  const phaseLabels: Record<string, string> = {
    init: "Initialization",
    research: assessmentType === "digital_presence" ? "HTML Analysis" : "Web Research",
    analysis: "Dimension Scoring",
    complete: "Complete"
  };

  // AI Readiness dimension labels
  const aiReadinessLabels: Record<string, string> = {
    data: "Data Infrastructure",
    strategy: "AI Strategy",
    talent: "Talent & Skills",
    use_cases: "Use Cases",
    governance: "Governance",
    ethics: "AI Ethics",
    roi_measurement: "ROI Measurement",
    tech_stack: "Tech Stack",
  };

  // Digital Presence dimension labels
  const digitalPresenceLabels: Record<string, string> = {
    technical_seo: "Technical SEO",
    content_quality: "Content Quality",
    on_page_seo: "On-Page SEO",
    structured_data: "Structured Data (AEO)",
    ai_content_readability: "AI Content Readability",
    faq_optimization: "FAQ Optimization",
    conversion_elements: "Conversion Elements (CRO)",
    trust_signals: "Trust Signals",
  };

  // Get labels based on result type or current form type
  const getDimensionLabels = () => {
    const resultType = result?.assessment_type || assessmentType;
    return resultType === "digital_presence" ? digitalPresenceLabels : aiReadinessLabels;
  };

  const dimensionLabels = getDimensionLabels();

  return (
    <div className="min-h-screen bg-[#0a0a0a] flex">
      {/* Left Panel - Activity Log */}
      <aside className="w-[400px] border-r border-[#1a1a1a] flex flex-col fixed h-full">
        <div className="px-4 py-3 border-b border-[#1a1a1a] flex items-center justify-between">
          <div className="flex items-center gap-2">
            <span className="text-[#10b981] text-sm font-medium">eidra</span>
            <span className="text-[#525252] text-xs">v1.0.0</span>
          </div>
          <div className="flex items-center gap-1.5">
            <div className={`status-dot ${appState === "progress" ? "status-active" : "status-pending"}`}></div>
            <span className="text-[#525252] text-xs">
              {appState === "form" ? "idle" : appState === "progress" ? "running" : "complete"}
            </span>
          </div>
        </div>

        <div className="px-4 py-2 border-b border-[#1a1a1a] text-xs text-[#525252]">
          Activity Log
        </div>

        <div
          ref={logContainerRef}
          className="flex-1 overflow-y-auto p-3 space-y-1"
        >
          {logs.length === 0 ? (
            <div className="text-[#525252] text-xs">
              No activity yet. Start an assessment to see logs.
            </div>
          ) : (
            groupLogsByPhase().map((group, gi) => {
              const visibleLogs = group.logs.filter(log => log.type !== "phase-start");
              const isLastGroup = gi === groupLogsByPhase().length - 1;

              return (
                <div key={gi} className="mb-2">
                  {/* Phase header - clickable to collapse */}
                  <div
                    onClick={() => togglePhaseCollapse(group.phase)}
                    className={`log-group-header flex items-center gap-2 py-1 ${
                      group.isActive ? "text-[#6366f1]" : "text-[#525252]"
                    }`}
                  >
                    <span className={`log-group-toggle ${group.isCollapsed ? "collapsed" : ""}`}>
                      {group.isCollapsed ? "+" : "-"}
                    </span>
                    <span className={`text-xs font-medium ${group.isActive ? "" : ""}`}>
                      {phaseLabels[group.phase] || group.phase}
                    </span>
                    {group.isActive && appState === "progress" && (
                      <span className="spinner ml-1"></span>
                    )}
                    {!group.isActive && group.phase !== "complete" && (
                      <span className="text-[#10b981] text-xs">[done]</span>
                    )}
                    {group.phase === "complete" && (
                      <span className="text-[#10b981] text-xs">[+]</span>
                    )}
                    <span className="text-[#404040] text-xs ml-auto">
                      {visibleLogs.length}
                    </span>
                  </div>

                  {/* Phase logs - collapsible */}
                  <div className={`log-group ${group.isCollapsed ? "collapsed" : ""} ${
                    group.isActive ? "phase-active" : "phase-complete"
                  }`}>
                    {visibleLogs.map((log, i) => {
                      const isCurrentStep = group.isActive && isLastGroup && i === visibleLogs.length - 1 && appState === "progress";
                      const isSubprocess = log.type === "url";

                      return (
                        <div key={i} className={`log-entry ${isSubprocess ? "ml-4 opacity-60" : ""}`}>
                          <span className="text-[#404040]">{log.timestamp}</span>
                          <span className={`ml-2 ${getLogColor(log.type)}`}>
                            {isCurrentStep ? (
                              <span className="active-step-indicator">{getLogIcon(log.type)}</span>
                            ) : (
                              getLogIcon(log.type)
                            )}
                          </span>
                          <span className={`ml-2 ${isCurrentStep ? "shimmer-text" : getLogColor(log.type)}`}>
                            {log.message}
                          </span>
                          {log.detail && (
                            <span className="text-[#525252] ml-1">- {log.detail}</span>
                          )}
                        </div>
                      );
                    })}
                  </div>
                </div>
              );
            })
          )}
          {appState === "progress" && logs.length > 0 && (
            <div className="log-entry mt-2 border-t border-[#1a1a1a] pt-2">
              <span className="text-[#404040]">{new Date().toLocaleTimeString("en-US", { hour12: false, hour: "2-digit", minute: "2-digit", second: "2-digit" })}</span>
              <span className="ml-2 text-[#10b981] active-step-indicator">[*]</span>
              <span className="ml-2 shimmer-text">Waiting for response...</span>
            </div>
          )}
        </div>

        {/* Progress indicator */}
        {appState === "progress" && status && (
          <div className="px-4 py-3 border-t border-[#1a1a1a]">
            <div className="flex items-center justify-between text-xs mb-2">
              <span className="text-[#a3a3a3]">{status.message}</span>
              <span className="text-[#10b981]">{status.progress}%</span>
            </div>
            <div className="score-bar">
              <div className="score-bar-fill" style={{ width: `${status.progress}%` }}></div>
            </div>
          </div>
        )}
      </aside>

      {/* Main Content */}
      <main className="flex-1 ml-[400px] min-h-screen">
        {/* Header */}
        <header className="px-8 py-4 border-b border-[#1a1a1a] flex items-center justify-between">
          <div>
            <h1 className="text-sm text-[#e5e5e5]">
              {appState === "form" ? "New Assessment" :
               appState === "progress" ? `Assessing: ${companyName}` :
               `Results: ${result?.company_name}`}
            </h1>
          </div>
          <div className="flex items-center gap-4">
            {/* Previous Assessments Dropdown */}
            {previousAssessments.length > 0 && (
              <div className="relative" ref={dropdownRef}>
                <button
                  onClick={() => setShowDropdown(!showDropdown)}
                  className="text-xs text-[#a3a3a3] hover:text-[#e5e5e5] transition-colors flex items-center gap-1"
                >
                  [history: {previousAssessments.length}]
                  <span className={`transition-transform ${showDropdown ? "rotate-180" : ""}`}>v</span>
                </button>

                {showDropdown && (
                  <div className="absolute right-0 top-full mt-2 w-72 bg-[#141414] border border-[#1a1a1a] z-50 max-h-80 overflow-y-auto">
                    <div className="px-3 py-2 border-b border-[#1a1a1a] text-xs text-[#525252]">
                      Previous Assessments
                    </div>
                    {previousAssessments.map((a) => (
                      <button
                        key={a.assessment_id}
                        onClick={() => handleLoadAssessment(a.assessment_id)}
                        className="w-full px-3 py-2 text-left hover:bg-[#1a1a1a] transition-colors border-b border-[#1a1a1a] last:border-b-0"
                      >
                        <div className="flex items-center justify-between text-xs">
                          <span className="text-[#e5e5e5]">{a.company_name}</span>
                          <span className="text-[#10b981]">{a.overall_score}</span>
                        </div>
                        <div className="flex items-center justify-between text-xs mt-1">
                          <div className="flex items-center gap-2">
                            <span className="text-[#6366f1]">{a.assessment_type === "digital_presence" ? "DP" : "AI"}</span>
                            <span className="text-[#525252]">{a.overall_maturity_level}</span>
                          </div>
                          <span className="text-[#404040]">
                            {new Date(a.timestamp).toLocaleDateString()}
                          </span>
                        </div>
                      </button>
                    ))}
                  </div>
                )}
              </div>
            )}

            {appState === "results" && (
              <button
                onClick={handleNewAssessment}
                className="text-xs text-[#10b981] hover:text-[#059669] transition-colors"
              >
                [new assessment]
              </button>
            )}
          </div>
        </header>

        <div className="p-8">
          {error && (
            <div className="mb-6 p-3 border border-[#ef4444]/30 bg-[#ef4444]/5 text-xs">
              <span className="text-[#ef4444]">[error]</span>
              <span className="text-[#a3a3a3] ml-2">{error}</span>
            </div>
          )}

          {/* FORM STATE */}
          {appState === "form" && (
            <div className="max-w-lg">
              <div className="mb-8 text-xs text-[#525252]">
                {assessmentType === "digital_presence"
                  ? "Analyze website SEO, AEO (Answer Engine Optimization), and CRO. The agent will fetch and parse your website HTML to evaluate 8 digital presence dimensions."
                  : "Enter company details to begin AI readiness assessment. The agent will search public sources and evaluate 8 maturity dimensions."}
              </div>

              <form onSubmit={handleStartAssessment} className="space-y-6">
                {/* Assessment Type Selector */}
                <div>
                  <label className="block text-xs text-[#a3a3a3] mb-2">
                    assessment_type
                  </label>
                  <div className="flex gap-2">
                    <button
                      type="button"
                      onClick={() => setAssessmentType("ai_readiness")}
                      disabled={isLoading}
                      className={`flex-1 py-2.5 px-3 text-xs border transition-colors ${
                        assessmentType === "ai_readiness"
                          ? "bg-[#10b981]/10 border-[#10b981]/50 text-[#10b981]"
                          : "bg-[#141414] border-[#1a1a1a] text-[#525252] hover:border-[#2a2a2a]"
                      }`}
                    >
                      AI Readiness
                    </button>
                    <button
                      type="button"
                      onClick={() => setAssessmentType("digital_presence")}
                      disabled={isLoading}
                      className={`flex-1 py-2.5 px-3 text-xs border transition-colors ${
                        assessmentType === "digital_presence"
                          ? "bg-[#10b981]/10 border-[#10b981]/50 text-[#10b981]"
                          : "bg-[#141414] border-[#1a1a1a] text-[#525252] hover:border-[#2a2a2a]"
                      }`}
                    >
                      Digital Presence
                    </button>
                  </div>
                  <div className="mt-2 text-xs text-[#404040]">
                    {assessmentType === "digital_presence"
                      ? "SEO/AEO/CRO analysis via HTML parsing"
                      : "AI maturity via web research"}
                  </div>
                </div>

                <div>
                  <label className="block text-xs text-[#a3a3a3] mb-2">
                    company_name <span className="text-[#ef4444]">*</span>
                  </label>
                  <input
                    type="text"
                    placeholder="e.g., Microsoft"
                    value={companyName}
                    onChange={(e) => setCompanyName(e.target.value)}
                    disabled={isLoading}
                    required
                    className="w-full px-3 py-2.5 bg-[#141414] border border-[#1a1a1a] text-sm text-[#e5e5e5] placeholder:text-[#404040]"
                  />
                </div>

                <div>
                  <label className="block text-xs text-[#a3a3a3] mb-2">
                    website {assessmentType === "digital_presence"
                      ? <span className="text-[#ef4444]">*</span>
                      : <span className="text-[#525252]">(optional)</span>}
                  </label>
                  <input
                    type="url"
                    placeholder="https://example.com"
                    value={companyWebsite}
                    onChange={(e) => setCompanyWebsite(e.target.value)}
                    disabled={isLoading}
                    required={assessmentType === "digital_presence"}
                    className="w-full px-3 py-2.5 bg-[#141414] border border-[#1a1a1a] text-sm text-[#e5e5e5] placeholder:text-[#404040]"
                  />
                </div>

                <div>
                  <label className="block text-xs text-[#a3a3a3] mb-2">
                    industry <span className="text-[#525252]">(optional)</span>
                  </label>
                  <input
                    type="text"
                    placeholder="e.g., Technology, Healthcare"
                    value={industry}
                    onChange={(e) => setIndustry(e.target.value)}
                    disabled={isLoading}
                    className="w-full px-3 py-2.5 bg-[#141414] border border-[#1a1a1a] text-sm text-[#e5e5e5] placeholder:text-[#404040]"
                  />
                </div>

                <button
                  type="submit"
                  disabled={isLoading || !companyName.trim()}
                  className="w-full py-3 btn-primary text-sm disabled:opacity-50"
                >
                  {isLoading ? "initializing..." : "run assessment"}
                </button>
              </form>

              <div className="mt-8 pt-6 border-t border-[#1a1a1a]">
                <div className="text-xs text-[#525252] mb-3">Dimensions evaluated:</div>
                <div className="grid grid-cols-2 gap-2 text-xs">
                  {Object.entries(dimensionLabels).map(([key, label]) => (
                    <div key={key} className="flex items-center gap-2 text-[#a3a3a3]">
                      <span className="text-[#10b981]">-</span>
                      {label}
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* PROGRESS STATE */}
          {appState === "progress" && (
            <div className="max-w-2xl">
              <div className="mb-6">
                <div className="text-xs text-[#525252] mb-4">
                  {assessmentType === "digital_presence"
                    ? `Assessment running. The LangGraph ReAct agent is analyzing ${companyWebsite} for SEO/AEO/CRO factors across 8 digital presence dimensions.`
                    : `Assessment running. The LangGraph ReAct agent is querying multiple data sources and evaluating ${companyName} across 8 AI maturity dimensions.`}
                </div>

                <div className="terminal-block p-4">
                  <div className="text-xs text-[#525252] mb-3">// Process Overview</div>
                  <div className="space-y-2 text-xs">
                    <div className="flex items-center gap-3">
                      <span className={status?.status === "pending" ? "text-[#10b981] animate-pulse-subtle" : status?.status === "researching" || status?.status === "analyzing" || status?.status === "completed" ? "text-[#10b981]" : "text-[#404040]"}>
                        {status?.status === "pending" ? "[...]" : "[ok]"}
                      </span>
                      <span className="text-[#a3a3a3]">Initialize agent</span>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className={status?.status === "researching" ? "text-[#10b981] animate-pulse-subtle" : status?.status === "analyzing" || status?.status === "completed" ? "text-[#10b981]" : "text-[#404040]"}>
                        {status?.status === "researching" ? "[...]" : status?.status === "analyzing" || status?.status === "completed" ? "[ok]" : "[--]"}
                      </span>
                      <span className={status?.status === "researching" || status?.status === "analyzing" || status?.status === "completed" ? "text-[#a3a3a3]" : "text-[#404040]"}>
                        {assessmentType === "digital_presence" ? "HTML analysis (8 parsing tools)" : "Web research (5 search tools)"}
                      </span>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className={status?.status === "analyzing" ? "text-[#10b981] animate-pulse-subtle" : status?.status === "completed" ? "text-[#10b981]" : "text-[#404040]"}>
                        {status?.status === "analyzing" ? "[...]" : status?.status === "completed" ? "[ok]" : "[--]"}
                      </span>
                      <span className={status?.status === "analyzing" || status?.status === "completed" ? "text-[#a3a3a3]" : "text-[#404040]"}>
                        {assessmentType === "digital_presence" ? "SEO/AEO/CRO scoring (8 dimensions)" : "Dimension analysis (8 dimensions)"}
                      </span>
                    </div>
                    <div className="flex items-center gap-3">
                      <span className={status?.status === "completed" ? "text-[#10b981]" : "text-[#404040]"}>
                        {status?.status === "completed" ? "[ok]" : "[--]"}
                      </span>
                      <span className={status?.status === "completed" ? "text-[#a3a3a3]" : "text-[#404040]"}>
                        Generate recommendations
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              <div className="flex items-center justify-between text-xs text-[#525252]">
                <span>Estimated time: 2-3 minutes. Watch the activity log for real-time updates.</span>
                {elapsedTime > 0 && (
                  <span className="text-[#10b981] font-mono">
                    Elapsed: {Math.floor(elapsedTime / 60)}:{(elapsedTime % 60).toString().padStart(2, '0')}
                  </span>
                )}
              </div>
            </div>
          )}

          {/* RESULTS STATE */}
          {appState === "results" && result && (
            <div className="max-w-4xl">
              {/* Score Summary */}
              <div className="grid grid-cols-3 gap-6 mb-8">
                <div className="col-span-1 p-4 border border-[#1a1a1a] bg-[#141414]">
                  <div className="text-xs text-[#525252] mb-2">overall_score</div>
                  <div className="text-4xl font-bold text-[#10b981]">{result.overall_score}</div>
                  <div className="text-xs text-[#525252] mt-1">/100</div>
                  <div className="mt-3 score-bar">
                    <div className="score-bar-fill" style={{ width: `${result.overall_score}%` }}></div>
                  </div>
                </div>

                <div className="col-span-1 p-4 border border-[#1a1a1a] bg-[#141414]">
                  <div className="text-xs text-[#525252] mb-2">maturity_level</div>
                  <div className="text-lg text-[#e5e5e5] uppercase">{result.overall_maturity_level}</div>
                  <div className="text-xs text-[#525252] mt-2">
                    {result.overall_maturity_level === "initial" && "Ad-hoc, limited AI capabilities"}
                    {result.overall_maturity_level === "developing" && "Experimenting with AI initiatives"}
                    {result.overall_maturity_level === "defined" && "Established AI practices"}
                    {result.overall_maturity_level === "managed" && "Measured and controlled AI ops"}
                    {result.overall_maturity_level === "optimizing" && "Continuous AI improvement"}
                  </div>
                </div>

                <div className="col-span-1 p-4 border border-[#1a1a1a] bg-[#141414]">
                  <div className="text-xs text-[#525252] mb-2">assessment_meta</div>
                  <div className="space-y-1 text-xs">
                    <div><span className="text-[#525252]">type:</span> <span className="text-[#10b981]">{result.assessment_type === "digital_presence" ? "Digital Presence" : "AI Readiness"}</span></div>
                    <div><span className="text-[#525252]">company:</span> <span className="text-[#a3a3a3]">{result.company_name}</span></div>
                    {result.industry && <div><span className="text-[#525252]">industry:</span> <span className="text-[#a3a3a3]">{result.industry}</span></div>}
                    <div><span className="text-[#525252]">dimensions:</span> <span className="text-[#a3a3a3]">8</span></div>
                    <div><span className="text-[#525252]">sources:</span> <span className="text-[#a3a3a3]">{result.assessment_type === "digital_presence" ? "HTML parsing" : "5 search tools"}</span></div>
                  </div>
                </div>
              </div>

              {/* Research Summary */}
              <div className="mb-8 p-4 border border-[#1a1a1a] bg-[#141414]">
                <div className="text-xs text-[#525252] mb-3">// Research Summary</div>
                <div className="text-xs text-[#a3a3a3] leading-relaxed whitespace-pre-wrap">
                  {result.research_summary}
                </div>
              </div>

              {/* Dimension Scores */}
              <div className="mb-8">
                <div className="text-xs text-[#525252] mb-4">// Dimension Scores (click to expand)</div>
                <div className="space-y-2">
                  {Object.entries(result.dimension_scores).map(([key, dim]) => (
                    <div key={key} className="border border-[#1a1a1a]">
                      <button
                        onClick={() => setExpandedDimension(expandedDimension === key ? null : key)}
                        className="w-full p-3 flex items-center justify-between hover:bg-[#141414] transition-colors"
                      >
                        <div className="flex items-center gap-4">
                          <span className="text-[#10b981] text-xs">{expandedDimension === key ? "[-]" : "[+]"}</span>
                          <span className="text-xs text-[#a3a3a3]">{dimensionLabels[key] || key}</span>
                        </div>
                        <div className="flex items-center gap-4">
                          <div className="w-32 score-bar">
                            <div className="score-bar-fill" style={{ width: `${dim.score}%` }}></div>
                          </div>
                          <span className="text-xs text-[#10b981] w-8 text-right">{dim.score}</span>
                          <span className="text-xs text-[#525252] w-20">{dim.maturity_level}</span>
                        </div>
                      </button>

                      {expandedDimension === key && (
                        <div className="px-3 pb-3 pt-1 border-t border-[#1a1a1a] bg-[#0d0d0d]">
                          {/* Evidence */}
                          {dim.evidence && dim.evidence.length > 0 && (
                            <div className="mb-4">
                              <div className="text-xs text-[#525252] mb-2">evidence:</div>
                              <div className="space-y-1">
                                {dim.evidence.map((e, i) => (
                                  <div key={i} className="text-xs text-[#a3a3a3] flex gap-2">
                                    <span className="text-[#404040]">-</span>
                                    <span>{e}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Strengths */}
                          {dim.strengths && dim.strengths.length > 0 && (
                            <div className="mb-4">
                              <div className="text-xs text-[#525252] mb-2">strengths:</div>
                              <div className="space-y-1">
                                {dim.strengths.map((s, i) => (
                                  <div key={i} className="text-xs text-[#10b981] flex gap-2">
                                    <span className="text-[#10b981]/50">+</span>
                                    <span>{s}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Gaps */}
                          {dim.gaps && dim.gaps.length > 0 && (
                            <div className="mb-4">
                              <div className="text-xs text-[#525252] mb-2">gaps:</div>
                              <div className="space-y-1">
                                {dim.gaps.map((g, i) => (
                                  <div key={i} className="text-xs text-[#ef4444]/80 flex gap-2">
                                    <span className="text-[#ef4444]/50">-</span>
                                    <span>{g}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}

                          {/* Recommendations */}
                          {dim.recommendations && dim.recommendations.length > 0 && (
                            <div>
                              <div className="text-xs text-[#525252] mb-2">recommendations:</div>
                              <div className="space-y-1">
                                {dim.recommendations.map((r, i) => (
                                  <div key={i} className="text-xs text-[#a3a3a3] flex gap-2">
                                    <span className="text-[#525252]">{i + 1}.</span>
                                    <span>{r}</span>
                                  </div>
                                ))}
                              </div>
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>

              {/* Top Recommendations */}
              {result.recommendations && result.recommendations.length > 0 && (
                <div className="mb-8 p-4 border border-[#1a1a1a] bg-[#141414]">
                  <div className="text-xs text-[#525252] mb-3">// Top Recommendations</div>
                  <div className="space-y-2">
                    {result.recommendations.slice(0, 6).map((rec, i) => (
                      <div key={i} className="text-xs flex gap-3">
                        <span className="text-[#10b981]">[{i + 1}]</span>
                        <span className="text-[#a3a3a3]">{rec}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Consulting Opportunities */}
              {result.consulting_opportunities && result.consulting_opportunities.length > 0 && (
                <div className="p-4 border border-[#10b981]/30 bg-[#10b981]/5">
                  <div className="text-xs text-[#10b981] mb-3">// Consulting Opportunities</div>
                  <div className="space-y-3">
                    {result.consulting_opportunities.map((opp, i) => (
                      <div key={i} className="text-xs">
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-[#10b981]">$</span>
                          <span className="text-[#525252]">[{opp.priority}]</span>
                          {opp.category && <span className="text-[#6366f1]">[{opp.category}]</span>}
                          <span className="text-[#a3a3a3]">{dimensionLabels[opp.dimension] || opp.dimension}</span>
                        </div>
                        <div className="ml-4 text-[#a3a3a3]">{opp.opportunity}</div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
