'use client';

import { MessageCircle } from 'lucide-react';

interface ExampleQuestionsProps {
  onQuestionClick: (question: string) => void;
}

const EXAMPLE_QUESTIONS = [
  "What does Krishna say about dharma?",
  "How can I overcome fear and anxiety?",
  "What is the nature of the soul?",
  "How to practice detachment?",
  "What is karma yoga?",
  "How to find inner peace?",
];

export default function ExampleQuestions({ onQuestionClick }: ExampleQuestionsProps) {
  return (
    <div className="mb-6">
      <h3 className="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3 flex items-center gap-2">
        <MessageCircle className="w-4 h-4" />
        Try asking:
      </h3>
      <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
        {EXAMPLE_QUESTIONS.map((question, idx) => (
          <button
            key={idx}
            onClick={() => onQuestionClick(question)}
            className="text-left px-4 py-3 text-sm bg-white dark:bg-gray-800 border border-gray-200 dark:border-gray-700 rounded-lg hover:border-orange-400 hover:bg-orange-50 dark:hover:bg-orange-900/20 transition-all duration-200 hover:shadow-md"
          >
            <span className="text-gray-700 dark:text-gray-300">{question}</span>
          </button>
        ))}
      </div>
    </div>
  );
}
