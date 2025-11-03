'use client';

import { motion } from 'framer-motion';
import { useState } from 'react';

interface BookAnimationProps {
  onAnimationComplete?: () => void;
}

export default function BookAnimation({ onAnimationComplete }: BookAnimationProps) {
  const [isOpen, setIsOpen] = useState(false);

  const handleClick = () => {
    setIsOpen(true);
    setTimeout(() => {
      onAnimationComplete?.();
    }, 1500);
  };

  return (
    <div className="flex items-center justify-center min-h-screen bg-gradient-to-br from-orange-100 via-amber-50 to-yellow-100">
      <div className="relative perspective-1000">
        {/* Book Container */}
        <motion.div
          className="relative w-80 h-96 cursor-pointer"
          onClick={handleClick}
          initial={{ rotateY: 0 }}
          animate={{ rotateY: isOpen ? -180 : 0 }}
          transition={{ duration: 1.5, ease: 'easeInOut' }}
          style={{ transformStyle: 'preserve-3d' }}
        >
          {/* Book Cover - Front */}
          <motion.div
            className="absolute inset-0 bg-gradient-to-br from-orange-800 to-red-900 rounded-lg shadow-2xl border-4 border-amber-700"
            style={{
              backfaceVisibility: 'hidden',
              transformStyle: 'preserve-3d',
            }}
          >
            <div className="flex flex-col items-center justify-center h-full p-8 text-center">
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: isOpen ? 0 : 1, y: isOpen ? -20 : 0 }}
                transition={{ duration: 0.5 }}
              >
                <div className="text-6xl mb-6">🕉️</div>
                <h1 className="text-4xl font-bold text-amber-100 mb-4 font-serif">
                  Bhagavad Gita
                </h1>
                <p className="text-amber-200 text-lg">
                  Sacred Wisdom of the Ages
                </p>
                <p className="text-amber-300 text-sm mt-8 animate-pulse">
                  {!isOpen && 'Click to open →'}
                </p>
              </motion.div>
            </div>

            {/* Book Spine */}
            <div className="absolute left-0 w-8 h-full bg-gradient-to-r from-amber-900 to-orange-800 -ml-8 rounded-l-lg border-l-4 border-amber-700" />
          </motion.div>

          {/* Book Interior - Back */}
          <motion.div
            className="absolute inset-0 bg-amber-50 rounded-lg shadow-inner"
            style={{
              backfaceVisibility: 'hidden',
              transform: 'rotateY(180deg)',
            }}
          >
            <div className="flex items-center justify-center h-full p-8">
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: isOpen ? 1 : 0 }}
                transition={{ delay: 0.8, duration: 0.8 }}
                className="text-center"
              >
                <div className="text-orange-800 text-lg font-serif leading-relaxed">
                  <p className="mb-4 text-2xl">श्रीमद्भगवद्गीता</p>
                  <p className="italic">
                    "Seek wisdom from ancient teachings,<br />
                    Find answers to life's questions"
                  </p>
                </div>
              </motion.div>
            </div>
          </motion.div>
        </motion.div>

        {/* Glow Effect */}
        <motion.div
          className="absolute inset-0 bg-gradient-to-r from-orange-400 to-amber-400 rounded-lg blur-xl -z-10"
          initial={{ opacity: 0.3, scale: 0.9 }}
          animate={{
            opacity: isOpen ? 0.6 : 0.3,
            scale: isOpen ? 1.1 : 0.9,
          }}
          transition={{ duration: 1 }}
        />
      </div>
    </div>
  );
}
