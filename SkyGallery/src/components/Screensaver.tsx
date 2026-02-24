import { useEffect, useState, useCallback } from "react";
import { motion, AnimatePresence } from "framer-motion";
import { useSettings } from "@/hooks/useSettings";
import { useQuery } from "@tanstack/react-query";
import { api, getFileUrl } from "@/lib/api";
interface Photo {
  id: string;
  thumbnailPath?: string | null;
  originalPath?: string | null;
}

const IDLE_EVENTS = ["mousedown", "mousemove", "keydown", "scroll", "touchstart"];

export function Screensaver({ children }: { children: React.ReactNode }) {
  const { screensaverEnabled, screensaverMinutes } = useSettings();
  const [active, setActive] = useState(false);
  const [lastActivity, setLastActivity] = useState(Date.now());

  const { data: photos = [] } = useQuery({
    queryKey: ["photos", "approved"],
    queryFn: () => api<Photo[]>("/api/photos?status=approved"),
    enabled: screensaverEnabled && active,
  });

  const resetTimer = useCallback(() => {
    setLastActivity(Date.now());
    if (active) setActive(false);
  }, [active]);

  useEffect(() => {
    if (!screensaverEnabled || screensaverMinutes <= 0) return;
    const ms = screensaverMinutes * 60 * 1000;

    const onActivity = () => resetTimer();

    IDLE_EVENTS.forEach((e) => window.addEventListener(e, onActivity));

    const interval = setInterval(() => {
      if (Date.now() - lastActivity >= ms) setActive(true);
    }, 1000);

    return () => {
      IDLE_EVENTS.forEach((e) => window.removeEventListener(e, onActivity));
      clearInterval(interval);
    };
  }, [screensaverEnabled, screensaverMinutes, lastActivity, resetTimer]);

  const slides = photos.filter((p) => p.thumbnailPath || p.originalPath);
  const hasSlides = slides.length > 0;

  return (
    <>
      {children}
      <AnimatePresence>
        {screensaverEnabled && active && (
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.5 }}
            onClick={resetTimer}
            onKeyDown={(e) => e.key === "Escape" && resetTimer()}
            tabIndex={0}
            role="button"
            aria-label="Click to exit screensaver"
            className="fixed inset-0 z-[9998] flex items-center justify-center bg-black/95 cursor-pointer"
          >
            {hasSlides ? (
              <Slideshow slides={slides} />
            ) : (
              <div className="text-white/60 text-title">Sky Gallery</div>
            )}
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
}

function Slideshow({ slides }: { slides: Photo[] }) {
  const [idx, setIdx] = useState(0);

  useEffect(() => {
    const t = setInterval(
      () => setIdx((i) => (i + 1) % slides.length),
      5000
    );
    return () => clearInterval(t);
  }, [slides.length]);

  const photo = slides[idx];
  const src = getFileUrl(photo.thumbnailPath || photo.originalPath || "");

  return (
    <motion.div
      key={photo.id}
      initial={{ opacity: 0, scale: 0.98 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0 }}
      transition={{ duration: 0.6 }}
      className="max-w-[90vw] max-h-[90vh] flex items-center justify-center"
    >
      <img
        src={src}
        alt=""
        className="max-w-full max-h-[90vh] object-contain rounded-lg shadow-2xl"
      />
    </motion.div>
  );
}
