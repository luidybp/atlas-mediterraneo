import { CONFIG } from "./config.js";

export class TimelineEngine {
  constructor(initialYear = CONFIG.INITIAL_YEAR) {
    this.stops = CONFIG.TIMELINE_STOPS;
    this.currentYear = initialYear;
    this.isPlaying = false;
    this.speedMultiplier = 1; // 1x, 2x, 4x
    this.rafId = null;
    this.lastFrameTime = 0;
    this.listeners = new Set();
  }

  onChange(callback) {
    this.listeners.add(callback);
    return () => this.listeners.delete(callback);
  }

  #emit() {
    const payload = {
      year: this.currentYear,
      formatted: TimelineEngine.formatYear(this.currentYear),
      sliderPos: this.yearToSlider(this.currentYear),
      era: this.getCurrentEra(),
      isPlaying: this.isPlaying
    };
    this.listeners.forEach(fn => fn(payload));
  }

  static formatYear(year) {
    const rounded = Math.round(year);
    if (rounded < 0) return `${Math.abs(rounded)} a.C.`;
    if (rounded === 0) return "1 d.C.";
    return `${rounded} d.C.`;
  }

  sliderToYear(pos) {
    const clamped = Math.max(0, Math.min(1000, Number(pos)));
    for (let i = 0; i < this.stops.length - 1; i++) {
      const a = this.stops[i];
      const b = this.stops[i + 1];
      if (clamped >= a.pos && clamped <= b.pos) {
        const ratio = (clamped - a.pos) / (b.pos - a.pos);
        return Math.round(a.year + ratio * (b.year - a.year));
      }
    }
    return this.stops[this.stops.length - 1].year;
  }

  yearToSlider(year) {
    const minYear = this.stops[0].year;
    const maxYear = this.stops[this.stops.length - 1].year;
    const clamped = Math.max(minYear, Math.min(maxYear, Number(year)));

    for (let i = 0; i < this.stops.length - 1; i++) {
      const a = this.stops[i];
      const b = this.stops[i + 1];
      if (clamped >= a.year && clamped <= b.year) {
        const ratio = (clamped - a.year) / (b.year - a.year);
        return Math.round(a.pos + ratio * (b.pos - a.pos));
      }
    }
    return 1000;
  }

  getCurrentEra() {
    let active = this.stops[0];
    for (const stop of this.stops) {
      if (this.currentYear >= stop.year) active = stop;
    }
    return active;
  }

  setYear(year) {
    const minYear = this.stops[0].year;
    const maxYear = this.stops[this.stops.length - 1].year;
    const next = Math.round(Math.max(minYear, Math.min(maxYear, Number(year))));
    if (next === this.currentYear) return;
    this.currentYear = next;
    this.#emit();
  }

  setFromSlider(pos) {
    this.setYear(this.sliderToYear(pos));
  }

  jumpToEra(eraId) {
    const stop = this.stops.find(s => s.eraId === eraId);
    if (stop) {
      this.pause();
      this.setYear(stop.year);
    }
  }

  setSpeed(multiplier) {
    this.speedMultiplier = Number(multiplier) || 1;
  }

  play() {
    if (this.isPlaying) return;
    this.isPlaying = true;
    this.lastFrameTime = performance.now();
    this.#emit();

    const tick = now => {
      if (!this.isPlaying) return;
      const dtSeconds = (now - this.lastFrameTime) / 1000;
      this.lastFrameTime = now;

      // Avança na escala do slider (~24 unidades/seg em 1x) para fluidez uniforme entre eras
      const currentPos = this.yearToSlider(this.currentYear);
      const nextPos = currentPos + dtSeconds * 24 * this.speedMultiplier;

      if (nextPos >= 1000) {
        this.setFromSlider(1000);
        this.pause();
        return;
      }

      const nextYear = this.sliderToYear(nextPos);
      if (nextYear !== this.currentYear) {
        this.currentYear = nextYear;
        this.#emit();
      }
      this.rafId = requestAnimationFrame(tick);
    };

    this.rafId = requestAnimationFrame(tick);
  }

  pause() {
    if (!this.isPlaying) return;
    this.isPlaying = false;
    if (this.rafId) cancelAnimationFrame(this.rafId);
    this.rafId = null;
    this.#emit();
  }

  togglePlay() {
    if (this.isPlaying) this.pause();
    else this.play();
  }
}