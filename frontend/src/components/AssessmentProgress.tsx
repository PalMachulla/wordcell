"use client";

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";
import { Loader2, Search, BarChart3, CheckCircle2 } from "lucide-react";

interface AssessmentProgressProps {
  progress: number;
  status: string;
  message: string;
  companyName: string;
}

export function AssessmentProgress({ progress, status, message, companyName }: AssessmentProgressProps) {
  const getStatusIcon = () => {
    switch (status) {
      case "pending":
        return <Loader2 className="h-6 w-6 animate-spin text-primary" />;
      case "researching":
        return <Search className="h-6 w-6 animate-pulse text-primary" />;
      case "analyzing":
        return <BarChart3 className="h-6 w-6 animate-pulse text-primary" />;
      case "completed":
        return <CheckCircle2 className="h-6 w-6 text-green-500" />;
      default:
        return <Loader2 className="h-6 w-6 animate-spin text-primary" />;
    }
  };

  const getStatusText = () => {
    switch (status) {
      case "pending":
        return "Initializing assessment...";
      case "researching":
        return "Researching company information...";
      case "analyzing":
        return "Analyzing AI maturity...";
      case "completed":
        return "Assessment complete!";
      default:
        return "Processing...";
    }
  };

  return (
    <Card className="w-full max-w-2xl mx-auto">
      <CardHeader>
        <div className="flex items-center gap-3">
          {getStatusIcon()}
          <div className="flex-1">
            <CardTitle className="text-xl">Assessing {companyName}</CardTitle>
            <p className="text-sm text-muted-foreground mt-1">{getStatusText()}</p>
          </div>
        </div>
      </CardHeader>
      <CardContent className="space-y-4">
        <div className="space-y-2">
          <div className="flex justify-between text-sm">
            <span className="text-muted-foreground">{message}</span>
            <span className="font-medium">{progress}%</span>
          </div>
          <Progress value={progress} className="h-2" />
        </div>

        <div className="rounded-lg bg-muted/50 p-4 space-y-2">
          <div className="flex items-center gap-2 text-sm">
            <div className={`h-2 w-2 rounded-full ${progress >= 0 ? 'bg-primary' : 'bg-muted'}`} />
            <span className={progress >= 0 ? 'text-foreground' : 'text-muted-foreground'}>
              Queuing assessment
            </span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <div className={`h-2 w-2 rounded-full ${progress >= 30 ? 'bg-primary' : 'bg-muted'} ${progress > 0 && progress < 30 ? 'animate-pulse' : ''}`} />
            <span className={progress >= 30 ? 'text-foreground' : 'text-muted-foreground'}>
              Researching AI initiatives and capabilities
            </span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <div className={`h-2 w-2 rounded-full ${progress >= 70 ? 'bg-primary' : 'bg-muted'} ${progress >= 30 && progress < 70 ? 'animate-pulse' : ''}`} />
            <span className={progress >= 70 ? 'text-foreground' : 'text-muted-foreground'}>
              Analyzing maturity across 8 dimensions
            </span>
          </div>
          <div className="flex items-center gap-2 text-sm">
            <div className={`h-2 w-2 rounded-full ${progress === 100 ? 'bg-green-500' : 'bg-muted'} ${progress >= 70 && progress < 100 ? 'animate-pulse' : ''}`} />
            <span className={progress === 100 ? 'text-foreground' : 'text-muted-foreground'}>
              Generating recommendations
            </span>
          </div>
        </div>

        <p className="text-xs text-center text-muted-foreground">
          This typically takes 2-3 minutes. We're conducting comprehensive research using AI agents.
        </p>
      </CardContent>
    </Card>
  );
}
