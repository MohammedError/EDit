// The sound of an unveiling: a rising open chord, like struck glass, made in the browser (no audio file). It only ever
// plays from the employee's own press of the unveil button, which is what browsers require before sound, and only when
// they turned it on in their account (off by default). Each time is slightly retuned so it never repeats exactly.
let context = null;

export function chime() {
  try {
    const Audio = window.AudioContext || window.webkitAudioContext;
    if (!Audio) return;
    if (navigator.audioSession) navigator.audioSession.type = "ambient"; // Safari: mix with what else is playing
    context = context || new Audio();
    if (context.state === "suspended") context.resume();
    const now = context.currentTime + 0.03;
    const master = context.createGain();
    master.gain.value = 0.11;
    master.connect(context.destination);
    const detune = (Math.random() - 0.5) * 18; // cents
    // D, A, D, then a high F sharp as a shimmer: the notes arrive one after another, then ring out together.
    [[587.33, 0, "sine", 0.6], [880, 0.1, "sine", 0.5], [1174.66, 0.2, "sine", 0.42], [1479.98, 0.34, "triangle", 0.22]].forEach(
      ([frequency, at, type, peak]) => {
        const tone = context.createOscillator();
        const level = context.createGain();
        tone.type = type;
        tone.frequency.value = frequency;
        tone.detune.value = detune;
        level.gain.setValueAtTime(0.0001, now + at);
        level.gain.exponentialRampToValueAtTime(peak, now + at + 0.025);
        level.gain.exponentialRampToValueAtTime(0.001, now + at + 1.8);
        tone.connect(level).connect(master);
        tone.start(now + at);
        tone.stop(now + at + 1.9);
      },
    );
  } catch {
    /* no sound: the unveiling is complete without it */
  }
}
