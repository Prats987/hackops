import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Textarea } from './ui/textarea';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Alert, AlertDescription } from './ui/alert';
import { 
  FileText, 
  Search, 
  CheckCircle2, 
  XCircle, 
  AlertTriangle,
  ExternalLink,
  Clock,
  TrendingUp,
  Loader2,
  Brain,
  Target,
  Shield
} from 'lucide-react';
import { apiService, AnalysisResult } from '../services/api';

export const TextAnalysis: React.FC = () => {
  const [text, setText] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const analyzeText = async (inputText: string): Promise<void> => {
    setIsAnalyzing(true);
    setError(null);
    
    try {
      const analysisResult = await apiService.analyzeContent({
        text: inputText,
        user_id: 'current_user' // In real app, get from auth context
      });
      
      setResult(analysisResult);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Analysis failed');
      console.error('Analysis error:', err);
    } finally {
      setIsAnalyzing(false);
    }
  };

  const handleAnalyze = async () => {
    if (!text.trim()) return;
    await analyzeText(text);
  };

  const getVerdictIcon = (verdict: string) => {
    switch (verdict) {
      case 'LIKELY_RELIABLE':
        return <CheckCircle2 className="h-6 w-6 text-green-500" />;
      case 'LIKELY_FAKE':
        return <XCircle className="h-6 w-6 text-red-500" />;
      case 'QUESTIONABLE':
        return <AlertTriangle className="h-6 w-6 text-yellow-500" />;
      case 'NEEDS_VERIFICATION':
        return <Clock className="h-6 w-6 text-blue-500" />;
      default:
        return <AlertTriangle className="h-6 w-6 text-gray-500" />;
    }
  };

  const getVerdictColor = (verdict: string) => {
    switch (verdict) {
      case 'LIKELY_RELIABLE':
        return 'bg-green-100 text-green-800 border-green-200';
      case 'LIKELY_FAKE':
        return 'bg-red-100 text-red-800 border-red-200';
      case 'QUESTIONABLE':
        return 'bg-yellow-100 text-yellow-800 border-yellow-200';
      case 'NEEDS_VERIFICATION':
        return 'bg-blue-100 text-blue-800 border-blue-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const formatVerdict = (verdict: string) => {
    switch (verdict) {
      case 'LIKELY_RELIABLE':
        return 'Likely Reliable';
      case 'LIKELY_FAKE':
        return 'Likely Fake';
      case 'QUESTIONABLE':
        return 'Questionable';
      case 'NEEDS_VERIFICATION':
        return 'Needs Verification';
      default:
        return 'Unknown';
    }
  };

  return (
    <div className="space-y-10">
      <div className="space-y-4">
        <h1 className="text-5xl font-bold tracking-tight text-foreground font-poppins">
          Text Analysis
        </h1>
        <p className="text-xl text-muted-foreground font-medium max-w-4xl">
          Advanced linguistic analysis powered by machine learning algorithms for comprehensive authenticity verification and credibility assessment
        </p>
      </div>

      {/* Input Section */}
      <Card className="border-2 border-dashed border-muted-foreground/25 hover:border-primary/50 transition-colors">
        <CardHeader>
          <CardTitle className="flex items-center gap-3">
            <FileText className="h-6 w-6 text-primary" />
            Text Input
          </CardTitle>
          <CardDescription>
            Paste or type the news article, social media post, or any text content you want to analyze
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-6">
          <div className="space-y-2">
            <Textarea
              placeholder="Enter the text content to analyze for authenticity and credibility..."
              value={text}
              onChange={(e) => setText(e.target.value)}
              className="min-h-[200px] resize-none"
              disabled={isAnalyzing}
            />
            <div className="flex justify-between items-center text-sm text-muted-foreground">
              <span>{text.length} characters</span>
              <span>Minimum 50 characters recommended</span>
            </div>
          </div>
          
          <Button 
            onClick={handleAnalyze}
            disabled={!text.trim() || isAnalyzing}
            className="w-full"
            size="lg"
          >
            {isAnalyzing ? (
              <>
                <Loader2 className="mr-2 h-5 w-5 animate-spin" />
                Analyzing Content...
              </>
            ) : (
              <>
                <Search className="mr-2 h-5 w-5" />
                Analyze Text
              </>
            )}
          </Button>
        </CardContent>
      </Card>

      {/* Error Display */}
      {error && (
        <Alert variant="destructive">
          <AlertTriangle className="h-4 w-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}

      {/* Results Section */}
      {result && (
        <div className="space-y-8">
          {/* Main Result Card */}
          <Card className="border-2 border-primary/20 bg-gradient-to-r from-primary/5 to-transparent">
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center gap-3">
                  {getVerdictIcon(result.final_verdict)}
                  Analysis Result
                </CardTitle>
                <Badge className={`${getVerdictColor(result.final_verdict)} font-semibold`}>
                  {formatVerdict(result.final_verdict)}
                </Badge>
              </div>
              <CardDescription>
                Confidence Score: {(result.overall_confidence * 100).toFixed(1)}%
              </CardDescription>
            </CardHeader>
            <CardContent>
              <div className="space-y-4">
                <div className="space-y-2">
                  <div className="flex items-center justify-between text-sm">
                    <span>Confidence Level</span>
                    <span>{(result.overall_confidence * 100).toFixed(1)}%</span>
                  </div>
                  <Progress 
                    value={result.overall_confidence * 100} 
                    className="h-2"
                  />
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="text-center p-4 bg-muted/50 rounded-lg">
                    <Brain className="h-8 w-8 mx-auto mb-2 text-primary" />
                    <div className="font-semibold">ML Analysis</div>
                    <div className="text-sm text-muted-foreground">
                      {result.analysis_details.ml_analysis ? 'Completed' : 'Not Available'}
                    </div>
                  </div>
                  <div className="text-center p-4 bg-muted/50 rounded-lg">
                    <Target className="h-8 w-8 mx-auto mb-2 text-primary" />
                    <div className="font-semibold">Fact Check</div>
                    <div className="text-sm text-muted-foreground">
                      {result.analysis_details.factcheck_analysis ? 'Completed' : 'Not Available'}
                    </div>
                  </div>
                  <div className="text-center p-4 bg-muted/50 rounded-lg">
                    <Shield className="h-8 w-8 mx-auto mb-2 text-primary" />
                    <div className="font-semibold">Heuristic</div>
                    <div className="text-sm text-muted-foreground">
                      {result.analysis_details.heuristic_analysis ? 'Completed' : 'Not Available'}
                    </div>
                  </div>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Analysis Details */}
          {result.analysis_details && (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              {/* ML Analysis Details */}
              {result.analysis_details.ml_analysis && (
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Brain className="h-5 w-5" />
                      Machine Learning Analysis
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="flex justify-between">
                        <span>Prediction:</span>
                        <Badge variant="outline">
                          {result.analysis_details.ml_analysis.verdict}
                        </Badge>
                      </div>
                      <div className="flex justify-between">
                        <span>Confidence:</span>
                        <span>{(result.analysis_details.ml_analysis.confidence_score * 100).toFixed(1)}%</span>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* Heuristic Analysis Details */}
              {result.analysis_details.heuristic_analysis && (
                <Card>
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <Target className="h-5 w-5" />
                      Heuristic Analysis
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      <div className="flex justify-between">
                        <span>Verdict:</span>
                        <Badge variant="outline">
                          {result.analysis_details.heuristic_analysis.verdict}
                        </Badge>
                      </div>
                      <div className="flex justify-between">
                        <span>Confidence:</span>
                        <span>{(result.analysis_details.heuristic_analysis.confidence_score * 100).toFixed(1)}%</span>
                      </div>
                      {result.analysis_details.heuristic_analysis.metrics && (
                        <div className="space-y-2">
                          <div className="text-sm font-medium">Metrics:</div>
                          <div className="grid grid-cols-2 gap-2 text-sm">
                            <div>Suspicious phrases: {result.analysis_details.heuristic_analysis.metrics.suspicious_phrases}</div>
                            <div>Emotional words: {result.analysis_details.heuristic_analysis.metrics.emotional_words}</div>
                            <div>Caps ratio: {(result.analysis_details.heuristic_analysis.metrics.caps_ratio * 100).toFixed(1)}%</div>
                            <div>Text length: {result.analysis_details.heuristic_analysis.metrics.text_length}</div>
                          </div>
                        </div>
                      )}
                    </div>
                  </CardContent>
                </Card>
              )}

              {/* NewsAPI Analysis */}
              {result.analysis_details.newsapi_analysis && result.analysis_details.newsapi_analysis.articles && (
                <Card className="lg:col-span-2">
                  <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                      <ExternalLink className="h-5 w-5" />
                      Related News Articles
                    </CardTitle>
                    <CardDescription>
                      Found {result.analysis_details.newsapi_analysis.articles_found} related articles
                    </CardDescription>
                  </CardHeader>
                  <CardContent>
                    <div className="space-y-3">
                      {result.analysis_details.newsapi_analysis.articles.slice(0, 3).map((article: any, index: number) => (
                        <div key={index} className="p-3 border rounded-lg">
                          <div className="font-medium">{article.title}</div>
                          <div className="text-sm text-muted-foreground">{article.source?.name}</div>
                          <a 
                            href={article.url} 
                            target="_blank" 
                            rel="noopener noreferrer"
                            className="text-sm text-primary hover:underline"
                          >
                            Read more →
                          </a>
                        </div>
                      ))}
                    </div>
                  </CardContent>
                </Card>
              )}
            </div>
          )}

          {/* Analysis ID and Timestamp */}
          <div className="text-center text-sm text-muted-foreground">
            Analysis ID: {result.analysis_id} • Completed: {new Date(result.timestamp).toLocaleString()}
          </div>
        </div>
      )}
    </div>
  );
};