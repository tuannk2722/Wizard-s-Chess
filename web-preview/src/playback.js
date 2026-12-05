// One clip clock drives skeletal pose, the rigid prop and fracture visibility.
export class Playback {
  constructor(duration, impact, sample, onImpact) {
    this.duration = duration
    this.impact = impact
    this.sample = sample
    this.onImpact = onImpact
    this.id = 0
    this.reset()
  }

  reset() {
    this.playing = false
    this.started = false
    this.fired = false
    this.seek(0)
  }

  seek(time) {
    this.time = Math.max(0, Math.min(this.duration, time))
    this.sample(this.time)
  }

  skip() {
    this.playing = false
    this.time = this.duration
    this.sample(this.time, { clearDebris: true })
  }

  play() {
    if (this.time >= this.duration) this.reset()
    if (!this.started) {
      this.id++
      this.started = true
    }
    this.playing = true
  }

  advance(delta, loop) {
    if (!this.playing) return
    while (delta > 0) {
      const next = Math.min(this.time + delta, this.duration)
      if (!this.fired && this.time < this.impact && this.impact <= next) {
        this.sample(this.impact)
        this.onImpact(this.id, this.impact, next)
        this.fired = true
      }
      delta -= next - this.time
      this.seek(next)
      if (next < this.duration) break
      if (!loop) {
        this.playing = false
        break
      }
      this.seek(0)
    }
  }
}
