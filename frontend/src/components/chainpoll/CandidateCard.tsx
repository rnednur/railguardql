import { useState } from 'react';
import { Card, CardContent, CardHeader } from '../ui/Card';
import { Badge } from '../ui/Badge';
import { Button } from '../ui/Button';
import { PollCandidate } from '@/types/api.types';
import { STRATEGY_COLORS, STRATEGY_LABELS } from '@/config/constants';
import { CheckCircle2, Copy, Trophy } from 'lucide-react';
import { cn } from '@/utils/cn';

interface CandidateCardProps {
  candidate: PollCandidate;
  isWinner: boolean;
  isSelected: boolean;
  onSelect: () => void;
  winnerExplanation?: string[];
}

export function CandidateCard({
  candidate,
  isWinner,
  isSelected,
  onSelect,
  winnerExplanation,
}: CandidateCardProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = () => {
    navigator.clipboard.writeText(candidate.sql);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <Card
      className={cn(
        'relative',
        isWinner && 'ring-2 ring-green-500',
        isSelected && 'ring-2 ring-blue-500'
      )}
    >
      <CardHeader className="pb-3">
        <div className="flex items-center justify-between">
          <Badge className={STRATEGY_COLORS[candidate.context_strategy]}>
            {STRATEGY_LABELS[candidate.context_strategy]}
          </Badge>

          <div className="flex items-center gap-2">
            {isWinner && (
              <div className="flex items-center gap-1 text-sm text-green-600">
                <Trophy className="h-4 w-4" />
                <span className="font-medium">Winner</span>
              </div>
            )}

            <input
              type="radio"
              checked={isSelected}
              onChange={onSelect}
              className="h-4 w-4 cursor-pointer"
            />
          </div>
        </div>

        {/* Score breakdown */}
        <div className="mt-3">
          <div className="flex justify-between text-xs text-muted-foreground mb-2">
            <span>Score: {candidate.scores.total.toFixed(2)}</span>
          </div>
          <div className="flex gap-1 h-2 rounded-full overflow-hidden bg-muted">
            <div
              className="bg-green-500"
              style={{ width: `${(candidate.scores.exec_success / 7) * 100}%` }}
              title="Execution"
            />
            <div
              className="bg-blue-500"
              style={{ width: `${(candidate.scores.rule_adherence / 7) * 100}%` }}
              title="Rules"
            />
            <div
              className="bg-purple-500"
              style={{ width: `${(candidate.scores.schema_validity / 7) * 100}%` }}
              title="Schema"
            />
            <div
              className="bg-yellow-500"
              style={{ width: `${(candidate.scores.consistency / 7) * 100}%` }}
              title="Consistency"
            />
            <div
              className="bg-orange-500"
              style={{ width: `${(candidate.scores.example_affinity / 7) * 100}%` }}
              title="Examples"
            />
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        {/* SQL Display */}
        <div className="relative">
          <pre className="text-xs bg-muted p-3 rounded-md overflow-x-auto max-h-48">
            <code>{candidate.sql}</code>
          </pre>
          <Button
            size="sm"
            variant="ghost"
            className="absolute top-2 right-2"
            onClick={handleCopy}
          >
            {copied ? <CheckCircle2 className="h-4 w-4" /> : <Copy className="h-4 w-4" />}
          </Button>
        </div>

        {/* Result Preview */}
        {candidate.result_preview && candidate.result_preview.length > 0 && (
          <div>
            <div className="text-xs font-medium mb-2">Result Preview:</div>
            <div className="text-xs bg-muted p-2 rounded-md overflow-x-auto max-h-32">
              <pre>{JSON.stringify(candidate.result_preview.slice(0, 3), null, 2)}</pre>
            </div>
          </div>
        )}

        {/* Tables Used */}
        <div>
          <div className="text-xs font-medium mb-1">Tables:</div>
          <div className="flex flex-wrap gap-1">
            {candidate.diagnostics.tables.map((table) => (
              <Badge key={table} variant="outline" className="text-xs">
                {table}
              </Badge>
            ))}
          </div>
        </div>

        {/* Rules Fired */}
        {candidate.diagnostics.rules_fired.length > 0 && (
          <div>
            <div className="text-xs font-medium mb-1">
              Rules Applied ({candidate.diagnostics.rules_fired.length}):
            </div>
            <div className="space-y-1">
              {candidate.diagnostics.rules_fired.slice(0, 3).map((rule) => (
                <div key={rule.id} className="flex items-start gap-2 text-xs">
                  {rule.passed ? (
                    <CheckCircle2 className="h-3 w-3 text-green-500 flex-shrink-0 mt-0.5" />
                  ) : (
                    <span className="text-red-500 flex-shrink-0">✗</span>
                  )}
                  <span className="text-muted-foreground">{rule.description}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Winner Explanation */}
        {isWinner && winnerExplanation && (
          <div className="bg-green-50 dark:bg-green-900/20 p-3 rounded-md">
            <div className="text-xs font-medium text-green-800 dark:text-green-200 mb-2">
              Why this won:
            </div>
            <ul className="text-xs space-y-1 text-green-700 dark:text-green-300">
              {winnerExplanation.map((reason, idx) => (
                <li key={idx} className="flex items-start gap-2">
                  <span>•</span>
                  <span>{reason}</span>
                </li>
              ))}
            </ul>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
