"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { X, Download, Maximize2 } from "lucide-react";
import { DimensionScore } from "@/lib/api";

interface ArtifactPanelProps {
  isOpen: boolean;
  onClose: () => void;
  artifactType: string;
  artifactData: any;
}

export function ArtifactPanel({ isOpen, onClose, artifactType, artifactData }: ArtifactPanelProps) {
  if (!isOpen) return null;

  const renderArtifact = () => {
    switch (artifactType) {
      case "maturity-radar":
        return <MaturityRadarChart data={artifactData} />;
      case "full-report":
        return <FullReportView data={artifactData} />;
      default:
        return <div className="text-muted-foreground">Artifact type not supported</div>;
    }
  };

  return (
    <div className="fixed right-0 top-0 h-full w-full md:w-1/2 lg:w-2/5 bg-background border-l shadow-2xl z-50 overflow-hidden animate-in slide-in-from-right duration-300">
      <div className="flex flex-col h-full">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b bg-muted/30">
          <h2 className="font-semibold">Detailed Analysis</h2>
          <div className="flex items-center gap-2">
            <Button variant="ghost" size="icon" onClick={() => {}}>
              <Download className="h-4 w-4" />
            </Button>
            <Button variant="ghost" size="icon" onClick={() => {}}>
              <Maximize2 className="h-4 w-4" />
            </Button>
            <Button variant="ghost" size="icon" onClick={onClose}>
              <X className="h-4 w-4" />
            </Button>
          </div>
        </div>

        {/* Content */}
        <div className="flex-1 overflow-y-auto p-6">
          {renderArtifact()}
        </div>
      </div>
    </div>
  );
}

function MaturityRadarChart({ data }: { data: Record<string, DimensionScore> }) {
  const dimensionLabels: Record<string, string> = {
    data: "Data",
    strategy: "Strategy",
    talent: "Talent",
    use_cases: "Use Cases",
    governance: "Governance",
    ethics: "Ethics",
    roi_measurement: "ROI",
    tech_stack: "Tech Stack",
  };

  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Maturity Overview</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-6">
            {/* Simplified radar-like visualization */}
            <div className="grid grid-cols-2 gap-4">
              {Object.entries(data).map(([key, dimension]) => {
                const percentage = dimension.score;
                const radius = 60;
                const circumference = 2 * Math.PI * radius;
                const strokeDashoffset = circumference - (percentage / 100) * circumference;

                return (
                  <div key={key} className="flex flex-col items-center space-y-2">
                    <div className="relative w-32 h-32">
                      <svg className="w-full h-full transform -rotate-90">
                        <circle
                          cx="64"
                          cy="64"
                          r={radius}
                          stroke="currentColor"
                          strokeWidth="8"
                          fill="none"
                          className="text-muted"
                        />
                        <circle
                          cx="64"
                          cy="64"
                          r={radius}
                          stroke="currentColor"
                          strokeWidth="8"
                          fill="none"
                          strokeDasharray={circumference}
                          strokeDashoffset={strokeDashoffset}
                          className="text-primary transition-all duration-1000"
                          strokeLinecap="round"
                        />
                      </svg>
                      <div className="absolute inset-0 flex items-center justify-center">
                        <span className="text-2xl font-bold">{dimension.score}</span>
                      </div>
                    </div>
                    <span className="text-sm font-medium text-center">
                      {dimensionLabels[key] || key}
                    </span>
                    <span className="text-xs text-muted-foreground">
                      {dimension.maturity_level}
                    </span>
                  </div>
                );
              })}
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Detailed Breakdown */}
      {Object.entries(data).map(([key, dimension]) => (
        <Card key={key}>
          <CardHeader>
            <CardTitle className="text-lg">{dimensionLabels[key] || key}</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div>
              <h4 className="font-medium text-sm mb-2">Strengths</h4>
              <ul className="space-y-1">
                {dimension.strengths.map((strength, idx) => (
                  <li key={idx} className="text-sm text-muted-foreground flex items-start gap-2">
                    <span className="text-green-500 mt-1">•</span>
                    <span>{strength}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h4 className="font-medium text-sm mb-2">Gaps</h4>
              <ul className="space-y-1">
                {dimension.gaps.map((gap, idx) => (
                  <li key={idx} className="text-sm text-muted-foreground flex items-start gap-2">
                    <span className="text-orange-500 mt-1">•</span>
                    <span>{gap}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div>
              <h4 className="font-medium text-sm mb-2">Recommendations</h4>
              <ul className="space-y-1">
                {dimension.recommendations.map((rec, idx) => (
                  <li key={idx} className="text-sm text-muted-foreground flex items-start gap-2">
                    <span className="text-primary mt-1">•</span>
                    <span>{rec}</span>
                  </li>
                ))}
              </ul>
            </div>

            {dimension.evidence && dimension.evidence.length > 0 && (
              <div>
                <h4 className="font-medium text-sm mb-2">Evidence</h4>
                <ul className="space-y-1">
                  {dimension.evidence.map((evidence, idx) => (
                    <li key={idx} className="text-xs text-muted-foreground flex items-start gap-2">
                      <span className="mt-1">→</span>
                      <span>{evidence}</span>
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </CardContent>
        </Card>
      ))}
    </div>
  );
}

function FullReportView({ data }: { data: any }) {
  return (
    <div className="space-y-6">
      <Card>
        <CardHeader>
          <CardTitle>Full Assessment Report</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="prose prose-sm max-w-none">
            <p className="text-muted-foreground">
              Complete analysis and recommendations for {data.company_name}
            </p>
            <div className="mt-4 p-4 bg-muted/50 rounded-lg">
              <pre className="text-xs whitespace-pre-wrap">
                {JSON.stringify(data, null, 2)}
              </pre>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
