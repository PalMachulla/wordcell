"use client";

import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Progress } from "@/components/ui/progress";
import { AssessmentResult } from "@/lib/api";
import { TrendingUp, AlertCircle, CheckCircle2, Target, ExternalLink } from "lucide-react";

interface AssessmentResultsProps {
  result: AssessmentResult;
  onViewArtifact: (type: string, data: any) => void;
}

export function AssessmentResults({ result, onViewArtifact }: AssessmentResultsProps) {
  const getMaturityColor = (level: string) => {
    switch (level.toLowerCase()) {
      case "initial":
        return "text-red-500";
      case "developing":
        return "text-orange-500";
      case "defined":
        return "text-yellow-500";
      case "managed":
        return "text-blue-500";
      case "optimizing":
        return "text-green-500";
      default:
        return "text-muted-foreground";
    }
  };

  const getScoreColor = (score: number) => {
    if (score >= 80) return "text-green-600";
    if (score >= 60) return "text-blue-600";
    if (score >= 40) return "text-yellow-600";
    if (score >= 20) return "text-orange-600";
    return "text-red-600";
  };

  const dimensionLabels: Record<string, string> = {
    data: "Data Infrastructure",
    strategy: "AI Strategy & Vision",
    talent: "Talent & Skills",
    use_cases: "Use Cases & Applications",
    governance: "Governance & Risk",
    ethics: "Ethics & Responsibility",
    roi_measurement: "ROI Measurement",
    tech_stack: "Technology Stack",
  };

  return (
    <div className="space-y-6 pb-8">
      {/* Overall Score */}
      <Card>
        <CardHeader className="text-center pb-4">
          <CardTitle className="text-3xl">
            {result.company_name} AI Readiness Assessment
          </CardTitle>
          <CardDescription>
            Overall Maturity Level:{" "}
            <span className={`font-semibold ${getMaturityColor(result.overall_maturity_level)}`}>
              {result.overall_maturity_level.toUpperCase()}
            </span>
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="flex flex-col items-center space-y-4">
            <div className="relative w-48 h-48 flex items-center justify-center">
              <div className="absolute inset-0 rounded-full border-8 border-muted" />
              <div
                className="absolute inset-0 rounded-full border-8 border-primary transition-all duration-1000"
                style={{
                  clipPath: `polygon(50% 50%, 50% 0%, ${
                    result.overall_score >= 12.5 ? "100% 0%, " : ""
                  }${result.overall_score >= 37.5 ? "100% 100%, " : ""}${
                    result.overall_score >= 62.5 ? "0% 100%, " : ""
                  }${result.overall_score >= 87.5 ? "0% 0%, " : ""}50% 0%)`,
                }}
              />
              <div className="text-center z-10">
                <div className={`text-5xl font-bold ${getScoreColor(result.overall_score)}`}>
                  {result.overall_score}
                </div>
                <div className="text-sm text-muted-foreground">out of 100</div>
              </div>
            </div>

            <Button
              variant="outline"
              onClick={() => onViewArtifact("maturity-radar", result.dimension_scores)}
            >
              <TrendingUp className="mr-2 h-4 w-4" />
              View Detailed Analysis
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Executive Summary */}
      <Card>
        <CardHeader>
          <CardTitle>Executive Summary</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm leading-relaxed whitespace-pre-wrap">
            {result.research_summary}
          </p>
        </CardContent>
      </Card>

      {/* Dimension Scores */}
      <Card>
        <CardHeader>
          <CardTitle>Dimension Scores</CardTitle>
          <CardDescription>Assessment across 8 key dimensions of AI maturity</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {Object.entries(result.dimension_scores).map(([key, dimension]) => (
              <div key={key} className="space-y-2">
                <div className="flex items-center justify-between">
                  <div className="flex items-center gap-2">
                    <span className="font-medium">{dimensionLabels[key] || key}</span>
                    <span className={`text-xs font-semibold px-2 py-0.5 rounded ${getMaturityColor(dimension.maturity_level)}`}>
                      {dimension.maturity_level}
                    </span>
                  </div>
                  <span className={`font-bold ${getScoreColor(dimension.score)}`}>
                    {dimension.score}
                  </span>
                </div>
                <Progress value={dimension.score} className="h-2" />
                <div className="flex items-start gap-2 text-xs text-muted-foreground">
                  <CheckCircle2 className="h-3 w-3 mt-0.5 flex-shrink-0" />
                  <span>
                    {dimension.strengths.length > 0
                      ? dimension.strengths[0]
                      : "Assessment complete"}
                  </span>
                </div>
                {dimension.gaps.length > 0 && (
                  <div className="flex items-start gap-2 text-xs text-muted-foreground">
                    <AlertCircle className="h-3 w-3 mt-0.5 flex-shrink-0" />
                    <span>{dimension.gaps[0]}</span>
                  </div>
                )}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Top Recommendations */}
      <Card>
        <CardHeader>
          <CardTitle>Top Recommendations</CardTitle>
          <CardDescription>Priority areas for improvement and consulting</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-3">
            {result.recommendations.slice(0, 5).map((rec, index) => (
              <div key={index} className="flex items-start gap-3 p-3 rounded-lg bg-muted/50">
                <Target className="h-5 w-5 mt-0.5 text-primary flex-shrink-0" />
                <p className="text-sm flex-1">{rec}</p>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Consulting Opportunities */}
      <Card>
        <CardHeader>
          <CardTitle>Consulting Opportunities</CardTitle>
          <CardDescription>Areas where expert guidance can accelerate progress</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-2">
            {result.consulting_opportunities.slice(0, 8).map((opp, index) => {
              const priorityColor =
                opp.priority === "high"
                  ? "bg-red-100 text-red-800 border-red-200"
                  : opp.priority === "medium"
                  ? "bg-yellow-100 text-yellow-800 border-yellow-200"
                  : "bg-blue-100 text-blue-800 border-blue-200";

              return (
                <div
                  key={index}
                  className="flex items-start gap-3 p-3 rounded-lg border bg-card"
                >
                  <span
                    className={`text-xs font-semibold px-2 py-1 rounded-md ${priorityColor}`}
                  >
                    {opp.priority.toUpperCase()}
                  </span>
                  <div className="flex-1">
                    <p className="text-xs font-medium text-muted-foreground mb-1">
                      {dimensionLabels[opp.dimension] || opp.dimension}
                    </p>
                    <p className="text-sm">{opp.opportunity}</p>
                  </div>
                </div>
              );
            })}
          </div>
        </CardContent>
      </Card>

      {/* Actions */}
      <Card>
        <CardContent className="pt-6">
          <div className="flex flex-col sm:flex-row gap-3">
            <Button className="flex-1" onClick={() => onViewArtifact("full-report", result)}>
              <ExternalLink className="mr-2 h-4 w-4" />
              View Full Report
            </Button>
            <Button variant="outline" className="flex-1">
              Download PDF
            </Button>
            <Button variant="outline" className="flex-1">
              Schedule Consultation
            </Button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
