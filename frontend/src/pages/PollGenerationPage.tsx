import { useState } from 'react';
import { useMutation, useQuery } from '@tanstack/react-query';
import { chainpollService } from '@/services/chainpoll.service';
import { catalogService } from '@/services/catalog.service';
import { Button } from '@/components/ui/Button';
import { Input } from '@/components/ui/Input';
import { Textarea } from '@/components/ui/Textarea';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/Card';
import { CandidateCard } from '@/components/chainpoll/CandidateCard';
import { Loader2, Sparkles } from 'lucide-react';

export default function PollGenerationPage() {
  const [question, setQuestion] = useState('');
  const [selectedCatalogId, setSelectedCatalogId] = useState('');
  const [selectedCandidateId, setSelectedCandidateId] = useState('');
  const [comment, setComment] = useState('');
  const [useCustomSql, setUseCustomSql] = useState(false);
  const [customSql, setCustomSql] = useState('');

  // Fetch catalogs
  const { data: catalogs } = useQuery({
    queryKey: ['catalogs'],
    queryFn: catalogService.getCatalogs,
  });

  // Generate SQL mutation
  const generateMutation = useMutation({
    mutationFn: chainpollService.generateSql,
    onSuccess: (data) => {
      // Auto-select winner
      setSelectedCandidateId(data.winner_id);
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

  const pollData = generateMutation.data;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <Sparkles className="h-8 w-8 text-primary" />
        <h1 className="text-3xl font-bold">ChainPoll SQL Generation</h1>
      </div>

      {/* Question Input */}
      <Card>
        <CardHeader>
          <CardTitle>Ask a Question</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="space-y-2">
            <label className="text-sm font-medium">Question</label>
            <Textarea
              placeholder="What was total revenue by region for last quarter?"
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              rows={3}
            />
          </div>

          <div className="space-y-2">
            <label className="text-sm font-medium">Catalog</label>
            <select
              className="flex h-10 w-full rounded-md border border-input bg-background px-3 py-2 text-sm"
              value={selectedCatalogId}
              onChange={(e) => setSelectedCatalogId(e.target.value)}
            >
              <option value="">Select a catalog...</option>
              {catalogs?.map((catalog) => (
                <option key={catalog.id} value={catalog.id}>
                  {catalog.name} ({catalog.dialect})
                </option>
              ))}
            </select>
          </div>

          <Button
            onClick={handleGenerate}
            disabled={generateMutation.isPending || !question || !selectedCatalogId}
            className="w-full"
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

      {/* 3 Candidate Cards */}
      {pollData && (
        <>
          <div>
            <h2 className="text-xl font-semibold mb-4">
              3 SQL Candidates (Question: {pollData.question})
            </h2>
            <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
              {pollData.candidates.map((candidate) => (
                <CandidateCard
                  key={candidate.id}
                  candidate={candidate}
                  isWinner={candidate.id === pollData.winner_id}
                  isSelected={candidate.id === selectedCandidateId}
                  onSelect={() => setSelectedCandidateId(candidate.id)}
                  winnerExplanation={
                    candidate.id === pollData.winner_id ? pollData.winner_explanation : undefined
                  }
                />
              ))}
            </div>
          </div>

          {/* Feedback Section */}
          <Card>
            <CardHeader>
              <CardTitle>Submit Feedback</CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="space-y-2">
                <label className="text-sm font-medium">
                  Selected Candidate:{' '}
                  {useCustomSql 
                    ? 'Custom SQL' 
                    : pollData.candidates.find((c) => c.id === selectedCandidateId)?.context_strategy || 'None'}
                </label>
                <p className="text-sm text-muted-foreground">
                  {useCustomSql 
                    ? '✓ You provided your own SQL query'
                    : selectedCandidateId === pollData.winner_id
                      ? '✓ You agree with the auto-selected winner'
                      : '⚠ You selected a different candidate than the winner'}
                </p>
              </div>

              {/* Custom SQL Option */}
              <div className="space-y-3">
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="useCustomSql"
                    checked={useCustomSql}
                    onChange={(e) => {
                      setUseCustomSql(e.target.checked);
                      if (!e.target.checked) {
                        setCustomSql('');
                      }
                    }}
                    className="h-4 w-4"
                  />
                  <label htmlFor="useCustomSql" className="text-sm font-medium">
                    None of the above - provide my own SQL query
                  </label>
                </div>
                
                {useCustomSql && (
                  <div className="space-y-2">
                    <label className="text-sm font-medium">Your SQL Query</label>
                    <Textarea
                      placeholder="Enter your custom SQL query here..."
                      value={customSql}
                      onChange={(e) => setCustomSql(e.target.value)}
                      rows={6}
                      className="font-mono text-sm"
                    />
                  </div>
                )}
              </div>

              <div className="space-y-2">
                <label className="text-sm font-medium">Comment (optional)</label>
                <Textarea
                  placeholder="Why did you choose this candidate?"
                  value={comment}
                  onChange={(e) => setComment(e.target.value)}
                  rows={3}
                />
              </div>

              <Button
                onClick={handleSubmitFeedback}
                disabled={feedbackMutation.isPending || (!useCustomSql && !selectedCandidateId) || (useCustomSql && !customSql.trim())}
                className="w-full"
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
        </>
      )}
    </div>
  );
}
