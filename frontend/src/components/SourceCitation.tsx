'use client';

import { BookOpen, ChevronDown, ChevronUp } from 'lucide-react';
import { useState } from 'react';

interface Source {
  text: string;
  metadata?: {
    chapter?: string;
    verse?: string;
  };
}

interface SourceCitationProps {
  sources: Source[];
}

export default function SourceCitation({ sources }: SourceCitationProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  if (!sources || sources.length === 0) return null;

  return (
    <div className="mt-3 border-t border-gray-200 dark:border-gray-700 pt-3">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center gap-2 text-sm text-gray-600 dark:text-gray-400 hover:text-orange-600 dark:hover:text-orange-400 transition-colors"
      >
        <BookOpen className="w-4 h-4" />
        <span>Source: {sources.length} passage{sources.length > 1 ? 's' : ''} from Bhagavad Gita</span>
        {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
      </button>

      {isExpanded && (
        <div className="mt-2 space-y-2">
          {sources.map((source, idx) => (
            <div
              key={idx}
              className="text-xs bg-gray-50 dark:bg-gray-800/50 p-3 rounded border-l-2 border-orange-400"
            >
              <p className="text-gray-700 dark:text-gray-300 italic leading-relaxed">
                "{source.text.substring(0, 200)}{source.text.length > 200 ? '...' : ''}"
              </p>
              {source.metadata && (source.metadata.chapter || source.metadata.verse) && (
                <p className="text-gray-500 dark:text-gray-500 mt-1 font-medium">
                  {source.metadata.chapter && `Chapter ${source.metadata.chapter}`}
                  {source.metadata.chapter && source.metadata.verse && ', '}
                  {source.metadata.verse && `Verse ${source.metadata.verse}`}
                </p>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
