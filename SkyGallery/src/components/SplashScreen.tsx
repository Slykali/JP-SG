import { useEffect, useState } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { Plane } from "lucide-react";

const MESSAGES = [
  "Preparing your gallery...",
  "Loading aviation goodness...",
  "Almost there...",
  "Setting up the runway...",
  "Optimizing your experience...",
];

function randomBetween(min: number, max: number) {
  return Math.floor(Math.random() * (max - min + 1)) + min;
}

interface SplashScreenProps {
  children: React.ReactNode;
}

export function SplashScreen({ children }: SplashScreenProps) {
  const [ready, setReady] = useState(false);
  const [progress, setProgress] = useState(0);
  const [message, setMessage] = useState(MESSAGES[0]);

  useEffect(() => {
    const duration = randomBetween(800, 2000);
    const interval = 50;
    const steps = duration / interval;
    const stepValue = 100 / steps;

    let current = 0;
    const timer = setInterval(() => {
      current += stepValue;
      setProgress(Math.min(100, Math.round(current)));

      if (current >= 25) setMessage(MESSAGES[1]);
      if (current >= 50) setMessage(MESSAGES[2]);
      if (current >= 75) setMessage(MESSAGES[3]);
      if (current >= 95) setMessage(MESSAGES[4]);
    }, interval);

    const done = setTimeout(() => {
      clearInterval(timer);
      setProgress(100);
      setReady(true);
    }, duration);

    return () => {
      clearInterval(timer);
      clearTimeout(done);
    };
  }, []);

  return (
    <>
      <AnimatePresence>
        {!ready && (
          <motion.div
            key="splash"
            initial={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.25 }}
            className="fixed inset-0 z-[9999] flex flex-col items-center justify-center bg-[#1a1b1e]"
          >
            <motion.div
              initial={{ scale: 0.9, opacity: 0 }}
              animate={{ scale: 1, opacity: 1 }}
              transition={{ duration: 0.5, ease: "easeOut" }}
              className="flex flex-col items-center gap-8"
            >
              <div className="rounded-2xl bg-[#2b2d31] p-8 shadow-2xl">
                <Plane className="h-20 w-20 text-[#5865F2]" strokeWidth={1.5} />
              </div>
              <div className="text-center">
                <h1 className="text-2xl font-semibold text-white tracking-tight">
                  Sky Gallery
                </h1>
                <p className="mt-2 text-sm text-[#b9bbbe]">Light up the sky · {message}</p>
              </div>
              <div className="w-64">
                <div className="h-1 w-full overflow-hidden rounded-full bg-[#2b2d31]">
                  <motion.div
                    className="h-full bg-[#5865F2]"
                    initial={{ width: "0%" }}
                    animate={{ width: `${progress}%` }}
                    transition={{ duration: 0.1 }}
                  />
                </div>
              </div>
            </motion.div>
          </motion.div>
        )}
      </AnimatePresence>
      {children}
    </>
  );
}
