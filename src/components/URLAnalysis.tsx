import React, { useState } from 'react';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Badge } from './ui/badge';
import { Progress } from './ui/progress';
import { Alert, AlertDescription } from './ui/alert';
import { 
  Link, 
  Search, 
  CheckCircle2, 
  XCircle, 
  AlertTriangle,
  ExternalLink,
  Clock,
  Globe,
  Calendar,
  User,
  Loader2
} from 'lucide-react';
import { apiService, AnalysisResult } from '../services/api';

interface URLAnalysisResult {
  url: string;
  title: string;
  author: string;
  publishDate: string;
  domain: string;
  verdict: 'authentic' | 'fake' | 'misleading';
  confidence: number;
  processingTime: number;
  domainCredibility: number;
  contentAnalysis: {
    sentiment: string;
    readability: number;
    factualClaims: number;
    verifiedClaims: number;
  };
  sources: { title: string; url: string; match: number }[];
  reasoning: string;
}

export const URLAnalysis: React.FC = () => {
  const [url, setUrl] = useState('');
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const analyzeUrl = async (inputUrl: string): Promise<void> => {
    setIsAnalyzing(true);
    setError(null);
    
    try {
      const analysisResult = await apiService.analyzeContent({
        url: inputUrl,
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

  const isValidUrl = (url: string): boolean => {
    try {
      new URL(url);
      return true;
    } catch {
      return false;
    }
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

  const handleAnalyze = async () => {
    if (!url.trim() || !isValidUrl(url)) {
      setError('Please enter a valid URL');
      return;
    }
    await analyzeUrl(url);
  };



  return (
    <div className="space-y-10">
      <div className="space-y-4">
        <h1 className="text-5xl font-bold tracking-tight text-foreground font-poppins">
          URL Analysis
        </h1>
        <p className="text-xl text-muted-foreground font-medium max-w-4xl">
          Automated content extraction with comprehensive domain reputation analysis and publication verification
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-10">
        {/* Input Section */}
        <Card className="border-2 border-border bg-card shadow-xl">
          <CardHeader className="pb-8">
            <CardTitle className="flex items-center space-x-4 text-2xl font-poppins">
              <div className="p-3 bg-green-50 dark:bg-green-950/30 rounded-2xl shadow-lg">
                <Link className="h-7 w-7 text-green-600 dark:text-green-400" />
              </div>
              <span className="text-card-foreground">URL Input</span>
            </CardTitle>
            <CardDescription className="text-lg font-medium">
              Enter complete news article URLs for automated content extraction and comprehensive verification
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-8">
            <Input
              type="url"
              placeholder="https://news-organization.com/breaking-news-article"
              value={url}
              onChange={(e) => setUrl(e.target.value)}
              className="h-14 border-2 border-border focus:border-primary transition-all duration-200 text-base bg-input"
            />
            <div className="flex items-center justify-between pt-4 border-t-2 border-border">
              <div className="flex items-center space-x-6">
                <p className="text-base font-semibold text-muted-foreground">
                  Supports all major news platforms
                </p>
                {url.includes('http') && (
                  <Badge variant="secondary" className="text-sm px-3 py-1 bg-green-100 text-green-700 dark:bg-green-950/30 dark:text-green-400">
                    Valid URL format
                  </Badge>
                )}
              </div>
              <Button 
                onClick={handleAnalyze}
                disabled={!url.trim() || isAnalyzing}
                className="px-8 py-3 font-bold text-base shadow-lg hover:shadow-xl transition-all duration-200"
                size="lg"
              >
                <Search className="h-5 w-5 mr-3" />
                <span>{isAnalyzing ? 'Processing...' : 'Begin Analysis'}</span>
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Results Section */}
        <Card className="border-2 border-border bg-card shadow-xl">
          <CardHeader className="pb-8">
            <CardTitle className="flex items-center space-x-4 text-2xl font-poppins">
              <div className="p-3 bg-blue-50 dark:bg-blue-950/30 rounded-2xl shadow-lg">
                <Search className="h-7 w-7 text-blue-600 dark:text-blue-400" />
              </div>
              <span className="text-card-foreground">Analysis Results</span>
            </CardTitle>
            <CardDescription className="text-lg font-medium">
              Professional URL verification with comprehensive content and domain credibility assessment
            </CardDescription>
          </CardHeader>
          <CardContent>
            {isAnalyzing ? (
              <div className="space-y-8 py-12">
                <div className="flex flex-col items-center space-y-6">
                  <div className="relative">
                    <div className="animate-spin rounded-full h-16 w-16 border-4 border-primary/20 border-t-primary"></div>
                    <div className="absolute inset-0 flex items-center justify-center">
                      <div className="animate-pulse h-6 w-6 bg-primary rounded-full"></div>
                    </div>
                  </div>
                  <div className="text-center space-y-3">
                    <h3 className="text-xl font-bold text-card-foreground font-poppins">Processing URL</h3>
                    <p className="text-base text-muted-foreground font-medium">
                      Fetching content and analyzing domain credibility...
                    </p>
                  </div>
                </div>
                <div className="space-y-4">
                  <Progress value={Math.random() * 100} className="w-full h-3" />
                  <div className="grid grid-cols-2 gap-4 text-sm font-medium text-muted-foreground">
                    <div className="flex items-center space-x-2">
                      <div className="h-2 w-2 bg-blue-500 rounded-full animate-pulse"></div>
                      <span>Fetching article content</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <div className="h-2 w-2 bg-green-500 rounded-full animate-pulse"></div>
                      <span>Domain credibility check</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <div className="h-2 w-2 bg-purple-500 rounded-full animate-pulse"></div>
                      <span>Cross-referencing sources</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <div className="h-2 w-2 bg-orange-500 rounded-full animate-pulse"></div>
                      <span>Generating verdict</span>
                    </div>
                  </div>
                </div>
              </div>
            ) : result ? (
              <div className="space-y-6">
                {/* Article Info */}
                <div className="p-4 bg-gray-50 rounded-lg">
                  <h3 className="font-medium mb-2">{result.title}</h3>
                  <div className="grid grid-cols-2 gap-2 text-sm text-muted-foreground">
                    <div className="flex items-center space-x-1">
                      <User className="h-3 w-3" />
                      <span>{result.author}</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <Calendar className="h-3 w-3" />
                      <span>{result.publishDate}</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <Globe className="h-3 w-3" />
                      <span>{result.domain}</span>
                    </div>
                    <div className="flex items-center space-x-1">
                      <Clock className="h-3 w-3" />
                      <span>{result.processingTime.toFixed(1)}s</span>
                    </div>
                  </div>
                </div>

                {/* Verdict */}
                <div className={`p-4 rounded-lg ${getVerdictColor(result.verdict)}`}>
                  <div className="flex items-center space-x-2 mb-2">
                    {getVerdictIcon(result.verdict)}
                    <span className="font-semibold capitalize">{result.verdict}</span>
                  </div>
                  <div className="flex items-center space-x-4 text-sm">
                    <span>Confidence: {result.confidence}%</span>
                    <span>Domain Credibility: {result.domainCredibility}%</span>
                  </div>
                </div>

                {/* Content Analysis */}
                <div>
                  <h4 className="font-medium mb-3">Content Analysis</h4>
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span>Readability Score</span>
                        <span>{result.contentAnalysis.readability}%</span>
                      </div>
                      <Progress value={result.contentAnalysis.readability} />
                    </div>
                    <div className="space-y-2">
                      <div className="flex justify-between text-sm">
                        <span>Factual Claims</span>
                        <span>{result.contentAnalysis.verifiedClaims}/{result.contentAnalysis.factualClaims}</span>
                      </div>
                      <Progress value={(result.contentAnalysis.verifiedClaims / result.contentAnalysis.factualClaims) * 100} />
                    </div>
                  </div>
                  <div className="mt-3 flex items-center space-x-4 text-sm">
                    <Badge variant="outline">Sentiment: {result.contentAnalysis.sentiment}</Badge>
                  </div>
                </div>

                {/* Similar Sources */}
                <div>
                  <h4 className="font-medium mb-3">Similar Content Found</h4>
                  <div className="space-y-2">
                    {result.sources.map((source, index) => (
                      <div key={index} className="flex items-center justify-between p-2 bg-gray-50 rounded">
                        <div className="flex items-center space-x-2">
                          <ExternalLink className="h-3 w-3 text-gray-400" />
                          <span className="text-sm">{source.title}</span>
                        </div>
                        <Badge variant="secondary">
                          {source.match}% match
                        </Badge>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Reasoning */}
                <Alert>
                  <AlertTriangle className="h-4 w-4" />
                  <AlertDescription className="text-sm">
                    <strong>Analysis Reasoning:</strong> {result.reasoning}
                  </AlertDescription>
                </Alert>
              </div>
            ) : (
              <div className="text-center py-20">
                <div className="space-y-8">
                  <div className="relative">
                    <div className="p-8 bg-gradient-to-br from-blue-50 via-cyan-50 to-green-50 dark:from-blue-950/30 dark:via-cyan-950/30 dark:to-green-950/30 rounded-3xl w-fit mx-auto shadow-lg">
                      <div className="relative">
                        <Link className="h-20 w-20 text-blue-600 dark:text-blue-400" />
                        <div className="absolute -top-2 -right-2 p-2 bg-green-500 rounded-full shadow-lg">
                          <Search className="h-5 w-5 text-white" />
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="space-y-4">
                    <h3 className="text-2xl font-bold text-card-foreground font-poppins">
                      Analysis Ready
                    </h3>
                    <p className="text-muted-foreground max-w-md mx-auto text-base leading-relaxed font-medium">
                      Submit a news article URL to begin comprehensive content extraction and domain verification analysis
                    </p>
                  </div>
                  <div className="grid grid-cols-2 gap-6 max-w-lg mx-auto">
                    <div className="flex items-center space-x-3 text-muted-foreground">
                      <div className="p-2 bg-green-100 dark:bg-green-950/30 rounded-full">
                        <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                      </div>
                      <span className="text-sm font-medium">Content extraction</span>
                    </div>
                    <div className="flex items-center space-x-3 text-muted-foreground">
                      <div className="p-2 bg-green-100 dark:bg-green-950/30 rounded-full">
                        <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                      </div>
                      <span className="text-sm font-medium">Domain verification</span>
                    </div>
                    <div className="flex items-center space-x-3 text-muted-foreground">
                      <div className="p-2 bg-green-100 dark:bg-green-950/30 rounded-full">
                        <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                      </div>
                      <span className="text-sm font-medium">Source credibility</span>
                    </div>
                    <div className="flex items-center space-x-3 text-muted-foreground">
                      <div className="p-2 bg-green-100 dark:bg-green-950/30 rounded-full">
                        <CheckCircle2 className="h-4 w-4 text-green-600 dark:text-green-400" />
                      </div>
                      <span className="text-sm font-medium">Cross-referencing</span>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
};