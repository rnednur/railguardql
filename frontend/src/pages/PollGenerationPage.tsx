import { useState } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { chainpollService } from '@/services/chainpoll.service';
import { catalogService } from '@/services/catalog.service';
import { Button } from '@/components/ui/Button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/Card';
import { Textarea } from '@/components/ui/Textarea';
import { Badge } from '@/components/ui/Badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/Select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/Tabs';
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from '@/components/ui/Collapsible';
import { RadioGroup, RadioGroupItem } from '@/components/ui/RadioGroup';
import { Label } from '@/components/ui/Label';
import { Checkbox } from '@/components/ui/Checkbox';
import { Tooltip, TooltipContent, TooltipProvider, TooltipTrigger } from '@/components/ui/Tooltip';
import { Progress } from '@/components/ui/Progress';
import { Separator } from '@/components/ui/Separator';
import { ScrollArea } from '@/components/ui/ScrollArea';
import { Loader2, Sparkles, Database, Copy, Check, Info, ChevronDown, ChevronRight, AlertCircle } from 'lucide-react';
import { PollCandidate } from '@/types/api.types';

const getScoreColor = (score: number) => {
  if (score >= 5.6) return 'text-emerald-500';
  if (score >= 5.5) return 'text-blue-500';
  return 'text-amber-500';
};

const getStrategyColor = (name: string) => {
  if (name === 'SCHEMA_FIRST') return 'border-blue-500/50 bg-blue-500/5';
  if (name === 'EXAMPLE_FIRST') return 'border-emerald-500/50 bg-emerald-500/5';
  return 'border-purple-500/50 bg-purple-500/5';
};

const getStrategyBadgeColor = (name: string) => {
  if (name === 'SCHEMA_FIRST') return 'bg-blue-500/10 text-blue-500 border-blue-500/20';
  if (name === 'EXAMPLE_FIRST') return 'bg-emerald-500/10 text-emerald-500 border-emerald-500/20';
  return 'bg-purple-500/10 text-purple-500 border-purple-500/20';
};

const getStrategyLabel = (name: string) => {
  if (name === 'SCHEMA_FIRST') return 'Schema First';
  if (name === 'EXAMPLE_FIRST') return 'Example First';
  if (name === 'RULE_FIRST') return 'Rule First';
  return name;
};

export default function PollGenerationPage() {
  const [question, setQuestion] = useState('what was the total revenue last quarter');
  const [selectedCatalogId, setSelectedCatalogId] = useState('');
  const [selectedCandidateId, setSelectedCandidateId] = useState('');
  const [comment, setComment] = useState('');
  const [useCustomSql, setUseCustomSql] = useState(false);
  const [customSql, setCustomSql] = useState('');
  const [agreeWithWinner, setAgreeWithWinner] = useState(true);
  const [showHowItWorks, setShowHowItWorks] = useState(false);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  // Fetch catalogs
  const { data: catalogs } = useQuery({
    queryKey: ['catalogs'],
    queryFn: catalogService.getCatalogs,
  });

  // Generate SQL mutation
  const generateMutation = useMutation({
    mutationFn: chainpollService.generateSql,
    onSuccess: (data) => {
      setSelectedCandidateId(data.winner_id);
      setAgreeWithWinner(true);
    },
  });

  // Submit feedback mutation
  const feedbackMutation = useMutation({
    mutationFn: ({ pollId, data }: any) => chainpollService.submitFeedback(pollId, data),
    onSuccess: () => {
      alert('Feedback submitted successfully!');
    },
  });

  const handleGenerate = () => {
    if (!question || !selectedCatalogId) {
      alert('Please enter a question and select a catalog');
      return;
    }

    generateMutation.mutate({
      catalog_id: selectedCatalogId,
      question,
      use_rules: true,
      use_cache: true,
    });
  };

  const handleSubmitFeedback = () => {
    if (!useCustomSql && !selectedCandidateId) {
      alert('Please select a candidate or provide custom SQL');
      return;
    }

    if (useCustomSql && !customSql.trim()) {
      alert('Please enter your custom SQL query');
      return;
    }

    feedbackMutation.mutate({
      pollId: generateMutation.data!.poll_id,
      data: {
        user_selected_candidate_id: useCustomSql ? null : selectedCandidateId,
        user_comment: comment || undefined,
        edited_sql: useCustomSql ? customSql.trim() : undefined,
        propose_rules: true,
      },
    });
  };

  const handleCopy = (id: string, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  const pollData = generateMutation.data;
  const winnerCandidate = pollData?.candidates.find((c: PollCandidate) => c.id === pollData.winner_id);

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border bg-card">
        <div className="container mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="flex items-center gap-2">
                <Database className="h-6 w-6 text-primary" />
                <h1 className="text-xl font-semibold">RailGuardQL</h1>
              </div>
            </div>
            <p className="text-sm text-muted-foreground">Text2SQL ChainPoll Framework</p>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          {/* Main Content */}
          <div className="lg:col-span-3 space-y-6">
            {/* Title Section */}
            <div className="flex items-center gap-3">
              <Sparkles className="h-6 w-6 text-primary" />
              <h2 className="text-2xl font-semibold">ChainPoll SQL Generation</h2>
            </div>

            {/* How It Works Collapsible */}
            <Collapsible open={showHowItWorks} onOpenChange={setShowHowItWorks}>
              <Card className="border-muted">
                <CollapsibleTrigger className="w-full">
                  <CardHeader className="cursor-pointer hover:bg-muted/50 transition-colors">
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Info className="h-4 w-4 text-muted-foreground" />
                        <CardTitle className="text-base">How ChainPoll Works</CardTitle>
                      </div>
                      {showHowItWorks ? (
                        <ChevronDown className="h-4 w-4 text-muted-foreground" />
                      ) : (
                        <ChevronRight className="h-4 w-4 text-muted-foreground" />
                      )}
                    </div>
                  </CardHeader>
                </CollapsibleTrigger>
                <CollapsibleContent>
                  <CardContent className="pt-0 space-y-3 text-sm text-muted-foreground">
                    <p>
                      ChainPoll generates SQL using three different strategies in parallel, then scores and ranks them
                      to find the best query.
                    </p>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
                      <div className="p-3 rounded-lg border border-blue-500/20 bg-blue-500/5">
                        <h4 className="font-medium text-blue-500 mb-1">Schema First</h4>
                        <p className="text-xs">Analyzes database schema structure to generate queries</p>
                      </div>
                      <div className="p-3 rounded-lg border border-emerald-500/20 bg-emerald-500/5">
                        <h4 className="font-medium text-emerald-500 mb-1">Example First</h4>
                        <p className="text-xs">Uses similar past queries as templates</p>
                      </div>
                      <div className="p-3 rounded-lg border border-purple-500/20 bg-purple-500/5">
                        <h4 className="font-medium text-purple-500 mb-1">Rule First</h4>
                        <p className="text-xs">Applies learned rules from feedback</p>
                      </div>
                    </div>
                    <p className="text-xs">Your feedback helps the system learn and improve accuracy over time.</p>
                  </CardContent>
                </CollapsibleContent>
              </Card>
            </Collapsible>

            {/* Question Input */}
            <Card>
              <CardHeader>
                <CardTitle>Ask a Question</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="question">Question</Label>
                  <Textarea
                    id="question"
                    value={question}
                    onChange={(e) => setQuestion(e.target.value)}
                    placeholder="Enter your question in natural language..."
                    className="min-h-[100px] resize-none"
                  />
                </div>
                <div className="space-y-2">
                  <Label htmlFor="catalog">Catalog</Label>
                  <Select value={selectedCatalogId} onValueChange={setSelectedCatalogId}>
                    <SelectTrigger id="catalog">
                      <SelectValue placeholder="Select a catalog..." />
                    </SelectTrigger>
                    <SelectContent>
                      {catalogs?.map((catalog) => (
                        <SelectItem key={catalog.id} value={catalog.id}>
                          {catalog.name} ({catalog.dialect})
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>
                <Button
                  onClick={handleGenerate}
                  disabled={generateMutation.isPending || !question || !selectedCatalogId}
                  className="w-full"
                  size="lg"
                >
                  {generateMutation.isPending ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Generating 3 Candidates...
                    </>
                  ) : (
                    'Generate SQL'
                  )}
                </Button>
              </CardContent>
            </Card>

            {/* SQL Candidates */}
            {pollData && (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold">
                    3 SQL Candidates
                    <span className="text-muted-foreground font-normal ml-2">(Question: {pollData.question})</span>
                  </h3>
                </div>

                <Tabs defaultValue="cards" className="w-full">
                  <TabsList className="grid w-full max-w-[400px] grid-cols-2">
                    <TabsTrigger value="cards">Card View</TabsTrigger>
                    <TabsTrigger value="compare">Compare View</TabsTrigger>
                  </TabsList>

                  <TabsContent value="cards" className="space-y-4 mt-4">
                    <div className="grid grid-cols-1 gap-4">
                      {pollData.candidates.map((candidate: PollCandidate) => {
                        const isWinner = candidate.id === pollData.winner_id;
                        return (
                          <Card
                            key={candidate.id}
                            className={`relative transition-all ${
                              isWinner
                                ? 'border-emerald-500/50 bg-emerald-500/5 shadow-lg shadow-emerald-500/10'
                                : getStrategyColor(candidate.context_strategy)
                            }`}
                          >
                            <CardHeader>
                              <div className="flex items-start justify-between">
                                <div className="space-y-2">
                                  <div className="flex items-center gap-2">
                                    <Badge variant="outline" className={getStrategyBadgeColor(candidate.context_strategy)}>
                                      {getStrategyLabel(candidate.context_strategy)}
                                    </Badge>
                                    {isWinner && (
                                      <Badge className="bg-emerald-500 text-white border-0">
                                        <Check className="h-3 w-3 mr-1" />
                                        Winner
                                      </Badge>
                                    )}
                                  </div>
                                  <div className="flex items-center gap-3">
                                    <TooltipProvider>
                                      <Tooltip>
                                        <TooltipTrigger asChild>
                                          <div className="flex items-center gap-2 cursor-help">
                                            <span className="text-sm text-muted-foreground">Score:</span>
                                            <span className={`text-2xl font-bold ${getScoreColor(candidate.scores.total)}`}>
                                              {candidate.scores.total.toFixed(2)}
                                            </span>
                                            <Info className="h-4 w-4 text-muted-foreground" />
                                          </div>
                                        </TooltipTrigger>
                                        <TooltipContent side="right" className="w-80">
                                          <div className="space-y-3">
                                            <p className="text-xs font-medium">Score Breakdown</p>
                                            <div className="space-y-2">
                                              <div className="space-y-1">
                                                <div className="flex items-center justify-between text-xs">
                                                  <span>Execution</span>
                                                  <span className="font-medium">{candidate.scores.exec_success}/10</span>
                                                </div>
                                                <Progress value={candidate.scores.exec_success * 10} className="h-1" />
                                              </div>
                                              <div className="space-y-1">
                                                <div className="flex items-center justify-between text-xs">
                                                  <span>Schema</span>
                                                  <span className="font-medium">{candidate.scores.schema_validity}/10</span>
                                                </div>
                                                <Progress value={candidate.scores.schema_validity * 10} className="h-1" />
                                              </div>
                                              <div className="space-y-1">
                                                <div className="flex items-center justify-between text-xs">
                                                  <span>Rules</span>
                                                  <span className="font-medium">{candidate.scores.rule_adherence}/10</span>
                                                </div>
                                                <Progress value={candidate.scores.rule_adherence * 10} className="h-1" />
                                              </div>
                                              <div className="space-y-1">
                                                <div className="flex items-center justify-between text-xs">
                                                  <span>Consistency</span>
                                                  <span className="font-medium">{candidate.scores.consistency}/10</span>
                                                </div>
                                                <Progress value={candidate.scores.consistency * 10} className="h-1" />
                                              </div>
                                              <div className="space-y-1">
                                                <div className="flex items-center justify-between text-xs">
                                                  <span>Examples</span>
                                                  <span className="font-medium">{candidate.scores.example_affinity}/10</span>
                                                </div>
                                                <Progress value={candidate.scores.example_affinity * 10} className="h-1" />
                                              </div>
                                            </div>
                                          </div>
                                        </TooltipContent>
                                      </Tooltip>
                                    </TooltipProvider>
                                  </div>
                                </div>
                                <Button
                                  variant="ghost"
                                  size="icon"
                                  onClick={() => handleCopy(candidate.id, candidate.sql)}
                                >
                                  {copiedId === candidate.id ? (
                                    <Check className="h-4 w-4 text-emerald-500" />
                                  ) : (
                                    <Copy className="h-4 w-4" />
                                  )}
                                </Button>
                              </div>
                            </CardHeader>
                            <CardContent className="space-y-4">
                              <div className="rounded-lg bg-muted/50 p-4 font-mono text-sm">
                                <pre className="whitespace-pre-wrap">{candidate.sql}</pre>
                              </div>

                              <div className="flex items-center gap-2 text-sm text-muted-foreground">
                                <span className="font-medium">Tables:</span>
                                {candidate.diagnostics.tables.map((table) => (
                                  <Badge key={table} variant="secondary" className="font-mono text-xs">
                                    {table}
                                  </Badge>
                                ))}
                              </div>

                              {isWinner && pollData.winner_explanation && (
                                <div className="space-y-2 pt-2 border-t border-border">
                                  <p className="text-sm font-medium text-emerald-500">Why this won:</p>
                                  <ul className="text-sm text-muted-foreground space-y-1 list-disc list-inside">
                                    {pollData.winner_explanation.map((reason: string, idx: number) => (
                                      <li key={idx}>{reason}</li>
                                    ))}
                                  </ul>
                                </div>
                              )}

                              {!isWinner && (
                                <Collapsible>
                                  <CollapsibleTrigger asChild>
                                    <Button variant="ghost" size="sm" className="w-full justify-between">
                                      <span className="text-xs text-muted-foreground">Why this didn't win</span>
                                      <ChevronDown className="h-3 w-3" />
                                    </Button>
                                  </CollapsibleTrigger>
                                  <CollapsibleContent className="pt-2">
                                    <p className="text-xs text-muted-foreground">
                                      Scored {(candidate.scores.total - (winnerCandidate?.scores.total || 0)).toFixed(2)} points lower than the winner.
                                    </p>
                                  </CollapsibleContent>
                                </Collapsible>
                              )}
                            </CardContent>
                          </Card>
                        );
                      })}
                    </div>
                  </TabsContent>

                  <TabsContent value="compare" className="mt-4">
                    <Card>
                      <CardContent className="p-6">
                        <div className="grid grid-cols-3 gap-4">
                          {pollData.candidates.map((candidate: PollCandidate) => (
                            <div key={candidate.id} className="space-y-3">
                              <div className="space-y-2">
                                <Badge variant="outline" className={getStrategyBadgeColor(candidate.context_strategy)}>
                                  {getStrategyLabel(candidate.context_strategy)}
                                </Badge>
                                <div className={`text-xl font-bold ${getScoreColor(candidate.scores.total)}`}>
                                  {candidate.scores.total.toFixed(2)}
                                </div>
                              </div>
                              <div className="space-y-2">
                                <div className="space-y-1">
                                  <div className="flex items-center justify-between text-xs">
                                    <span className="text-muted-foreground">Execution</span>
                                    <span className="font-medium">{candidate.scores.exec_success}</span>
                                  </div>
                                  <Progress value={candidate.scores.exec_success * 10} className="h-1" />
                                </div>
                                <div className="space-y-1">
                                  <div className="flex items-center justify-between text-xs">
                                    <span className="text-muted-foreground">Schema</span>
                                    <span className="font-medium">{candidate.scores.schema_validity}</span>
                                  </div>
                                  <Progress value={candidate.scores.schema_validity * 10} className="h-1" />
                                </div>
                                <div className="space-y-1">
                                  <div className="flex items-center justify-between text-xs">
                                    <span className="text-muted-foreground">Rules</span>
                                    <span className="font-medium">{candidate.scores.rule_adherence}</span>
                                  </div>
                                  <Progress value={candidate.scores.rule_adherence * 10} className="h-1" />
                                </div>
                                <div className="space-y-1">
                                  <div className="flex items-center justify-between text-xs">
                                    <span className="text-muted-foreground">Consistency</span>
                                    <span className="font-medium">{candidate.scores.consistency}</span>
                                  </div>
                                  <Progress value={candidate.scores.consistency * 10} className="h-1" />
                                </div>
                                <div className="space-y-1">
                                  <div className="flex items-center justify-between text-xs">
                                    <span className="text-muted-foreground">Examples</span>
                                    <span className="font-medium">{candidate.scores.example_affinity}</span>
                                  </div>
                                  <Progress value={candidate.scores.example_affinity * 10} className="h-1" />
                                </div>
                              </div>
                            </div>
                          ))}
                        </div>
                      </CardContent>
                    </Card>
                  </TabsContent>
                </Tabs>
              </div>
            )}

            {/* Feedback Section */}
            {pollData && (
              <Card>
                <CardHeader>
                  <CardTitle>Submit Feedback</CardTitle>
                  <CardDescription>
                    Help improve the system by providing feedback on the generated queries
                  </CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                  <div className="space-y-4">
                    <Label>Selected Candidate</Label>
                    <RadioGroup value={selectedCandidateId} onValueChange={setSelectedCandidateId}>
                      {pollData.candidates.map((candidate: PollCandidate) => (
                        <div key={candidate.id} className="flex items-center space-x-2">
                          <RadioGroupItem value={candidate.id} id={candidate.id} />
                          <Label htmlFor={candidate.id} className="flex items-center gap-2 cursor-pointer">
                            <span>{getStrategyLabel(candidate.context_strategy)}</span>
                            <span className="text-muted-foreground text-sm">
                              (Score: {candidate.scores.total.toFixed(2)})
                            </span>
                            {candidate.id === pollData.winner_id && (
                              <Badge variant="secondary" className="text-xs">
                                Auto-selected
                              </Badge>
                            )}
                          </Label>
                        </div>
                      ))}
                    </RadioGroup>
                  </div>

                  <Separator />

                  <div className="space-y-4">
                    <div className="flex items-center space-x-2">
                      <Checkbox
                        id="agree"
                        checked={agreeWithWinner}
                        onCheckedChange={(checked) => setAgreeWithWinner(checked as boolean)}
                      />
                      <Label htmlFor="agree" className="cursor-pointer">
                        You agree with the auto-selected winner
                      </Label>
                    </div>

                    <div className="flex items-center space-x-2">
                      <Checkbox
                        id="provide-own"
                        checked={useCustomSql}
                        onCheckedChange={(checked) => {
                          setUseCustomSql(checked as boolean);
                          if (!checked) setCustomSql('');
                        }}
                      />
                      <Label htmlFor="provide-own" className="cursor-pointer">
                        None of the above - provide my own SQL query
                      </Label>
                    </div>

                    {useCustomSql && (
                      <Textarea
                        placeholder="Enter your SQL query..."
                        value={customSql}
                        onChange={(e) => setCustomSql(e.target.value)}
                        className="font-mono text-sm min-h-[120px]"
                      />
                    )}
                  </div>

                  <div className="space-y-2">
                    <Label htmlFor="comment">Comment (optional)</Label>
                    <Textarea
                      id="comment"
                      value={comment}
                      onChange={(e) => setComment(e.target.value)}
                      placeholder="Why did you choose this candidate? What could be improved?"
                      className="min-h-[100px] resize-none"
                    />
                    <p className="text-xs text-muted-foreground">
                      Your feedback helps the system learn patterns and improve future query generation
                    </p>
                  </div>

                  <Button
                    onClick={handleSubmitFeedback}
                    disabled={
                      feedbackMutation.isPending ||
                      (!useCustomSql && !selectedCandidateId) ||
                      (useCustomSql && !customSql.trim())
                    }
                    className="w-full"
                    size="lg"
                  >
                    {feedbackMutation.isPending ? (
                      <>
                        <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                        Submitting...
                      </>
                    ) : (
                      'Submit Feedback & Propose Rules'
                    )}
                  </Button>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Sidebar - Quick Tips */}
          <div className="lg:col-span-1">
            <div className="sticky top-6 space-y-4">
              <Card className="border-blue-500/20 bg-blue-500/5">
                <CardHeader>
                  <CardTitle className="text-sm flex items-center gap-2">
                    <AlertCircle className="h-4 w-4 text-blue-500" />
                    Quick Tips
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-2 text-xs text-muted-foreground">
                  <p>• Review all candidates before selecting</p>
                  <p>• Check the score breakdown for insights</p>
                  <p>• Provide detailed feedback for better learning</p>
                  <p>• Use the compare view for quick metric analysis</p>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
