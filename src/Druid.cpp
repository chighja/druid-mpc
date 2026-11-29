// Druid.cpp - a Prophet-5-style 5-voice polysynth for the MPC, by BIG1990 (original design, not an emulation).
//
// SPDX-License-Identifier: MIT
//
// Per voice:  osc A (saw / pulse, combinable) + osc B (saw / tri / pulse, can be a low-frequency modulator) + noise
//             -> 24 dB resonant low-pass -> amp envelope; filter envelope, LFO with mod wheel.
// Poly-Mod:   filter envelope and osc B can modulate osc A frequency, osc A pulse width and the filter cutoff.
// Voice modes: Poly (5 voices) and Unison (one note on all 5 voices, glide).
// Master: Volume -> soft clip -> EQ -> Phaser -> Chorus -> Delay (fx_chain.h).
// Programs: factory programs selectable by Program Change or CC 3.
//
// Everything on the audio thread is allocation free.

#include <cstring>
#include "mpc_plugin.h"
#include "dsp/math.h"
#include "dsp/adsr.h"
#include "dsp/lfo.h"
#include "dsp/smoother.h"
#include "dsp/midi_cc.h"
#include "dsp/noise.h"
#include "dsp/tempo.h"
#include "fx_chain.h"

using namespace mpc::dsp;

namespace {

constexpr int kPresetCC = 3;      // CC 3 = select program 0..102 (fallback for Program Change)

// 4-pole ZDF ladder low-pass with soft-saturated feedback (same model as Sprocket).
class Ladder
{
public:
    void setSampleRate(double sr) { sr_ = (float)sr; }
    void reset() { s_[0] = s_[1] = s_[2] = s_[3] = 0.0f; }
    void set(float hz, float res01)
    {
        hz = clamp(hz, 20.0f, sr_ * 0.45f);
        const float g = std::tan(kPi * hz / sr_);
        G_ = g / (1.0f + g); b_ = 1.0f - G_;
        G2_ = G_ * G_; G3_ = G2_ * G_; G4_ = G2_ * G2_;
        k_ = clamp(res01, 0.0f, 1.0f) * 4.1f;
        invDen_ = 1.0f / (1.0f + k_ * G4_);
        comp_ = 1.0f + 0.25f * k_;
    }
    float process(float x)
    {
        const float S = b_ * (G3_ * s_[0] + G2_ * s_[1] + G_ * s_[2] + s_[3]);
        const float y4lin = (G4_ * x + S) * invDen_;
        const float u = fastTanh(x - k_ * y4lin);
        const float v1 = (u - s_[0]) * G_;  const float y1 = v1 + s_[0]; s_[0] = y1 + v1;
        const float v2 = (y1 - s_[1]) * G_; const float y2 = v2 + s_[1]; s_[1] = y2 + v2;
        const float v3 = (y2 - s_[2]) * G_; const float y3 = v3 + s_[2]; s_[2] = y3 + v3;
        const float v4 = (y3 - s_[3]) * G_; const float y4 = v4 + s_[3]; s_[3] = y4 + v4;
        return y4 * comp_;
    }
private:
    float sr_ = 44100.0f, s_[4] = {0, 0, 0, 0};
    float G_ = 0.1f, b_ = 0.9f, G2_ = 0.01f, G3_ = 0.001f, G4_ = 0.0001f, k_ = 0.0f, invDen_ = 1.0f, comp_ = 1.0f;
};

// 2-pole (12 dB) TPT state-variable low-pass.
class Svf2
{
public:
    void reset() { ic1_ = ic2_ = 0.0f; }
    void set(float hz, float res01, float sr)
    {
        hz = clamp(hz, 20.0f, sr * 0.45f);
        const float g = std::tan(kPi * hz / sr);
        const float k = 1.0f / (0.6f + clamp(res01, 0.0f, 1.0f) * 9.0f);
        a1_ = 1.0f / (1.0f + g * (g + k)); a2_ = g * a1_; a3_ = g * a2_;
    }
    float process(float x)
    {
        const float v3 = x - ic2_;
        const float v1 = a1_ * ic1_ + a2_ * v3;
        const float v2 = ic2_ + a2_ * ic1_ + a3_ * v3;
        ic1_ = flushDenormal(2.0f * v1 - ic1_); ic2_ = flushDenormal(2.0f * v2 - ic2_);
        return v2;
    }
private:
    float ic1_ = 0, ic2_ = 0, a1_ = 0.1f, a2_ = 0.1f, a3_ = 0.01f;
};

// PolyBLEP oscillator with external phase access (needed for hard sync and cross modulation).
struct Osc
{
    float ph = 0.0f;
    static float blep(float t, float dt)
    {
        if (t < dt) { t /= dt; return t + t - t * t - 1.0f; }
        if (t > 1.0f - dt) { t = (t - 1.0f) / dt; return t * t + t + t + 1.0f; }
        return 0.0f;
    }
    // mask bits: 1 saw, 2 pulse(pw), 4 triangle (any combination is summed).
    float tickMask(float dt, int mask, float pw, bool& wrapped, float& frac)
    {
        dt = clamp(dt, 1.0e-5f, 0.45f);
        float y = 0.0f; int cnt = 0;
        if (mask & 1) { y += 2.0f * ph - 1.0f - blep(ph, dt); ++cnt; }
        if (mask & 2)
        {
            float t2 = ph - pw; if (t2 < 0.0f) t2 += 1.0f;
            float p = (ph < pw ? 1.0f : -1.0f) + blep(ph, dt) - blep(t2, dt);
            p -= (2.0f * pw - 1.0f); y += p; ++cnt;
        }
        if (mask & 4) { y += 4.0f * std::fabs(ph - 0.5f) - 1.0f; ++cnt; }
        if (cnt > 1) y *= 0.7f;
        ph += dt; wrapped = false; frac = 0.0f;
        if (ph >= 1.0f) { ph -= 1.0f; wrapped = true; frac = ph / dt; }
        return y;
    }
    // wave: 0 tri, 1 saw, 2 pulse(pw), 3 square. Returns the sample; sets wrapped/frac when the phase wrapped.
    float tick(float dt, int wave, float pw, bool& wrapped, float& frac)
    {
        dt = clamp(dt, 1.0e-5f, 0.45f);
        float y;
        switch (wave)
        {
            case 0:  y = 4.0f * std::fabs(ph - 0.5f) - 1.0f; break;                       // triangle
            case 1:  y = 2.0f * ph - 1.0f - blep(ph, dt); break;                           // saw
            default:
            {
                const float w = (wave == 3) ? 0.5f : pw;
                float t2 = ph - w; if (t2 < 0.0f) t2 += 1.0f;
                y = (ph < w ? 1.0f : -1.0f) + blep(ph, dt) - blep(t2, dt);
                y -= (2.0f * w - 1.0f);                                                     // remove DC from narrow pulses
                break;
            }
        }
        ph += dt; wrapped = false; frac = 0.0f;
        if (ph >= 1.0f) { ph -= 1.0f; wrapped = true; frac = ph / dt; }
        return y;
    }
};


// Glide knob is 0..10; time grows roughly with the square of the knob (4 is about 0.2 s, 10 about 1.5 s).
static inline float glideKnobToMs(float g) { return g <= 0.0f ? 0.0f : 1500.0f * std::pow(g * 0.1f, 2.2f); }

} // namespace

class Druid : public mpc::Plugin
{
public:
    // [P] Parameter order is permanent (host automation uses the index).
    enum Params
    {
        kVolume, kMode, kGlide, kLegato, kDetune, kSpread, kBendRange, kDrift,
        kARange, kAWave, kAPW, kBRange, kBWave, kBPW, kBSemi, kBFine, kBKbd, kBLow, kSync,
        kALevel, kBLevel, kNoise,
        kPmEnv, kPmB, kPmFreqA, kPmPwA, kPmFilter,
        kCutoff, kReso, kEnvAmt, kKeyFollow, kVelSens,
        kFAttack, kFDecay, kFSustain, kFRelease, kAAttack, kADecay, kASustain, kARelease,
        kLfoShape, kLfoRate, kLfoDelay, kLfoAmount, kWheelAmount, kWmFreqA, kWmFreqB, kWmPwA, kWmPwB, kWmFilter,
        kFx,   // first effects parameter
        kEqOn = kFx, kEqLowFreq, kEqLowGain, kEqMidFreq, kEqMidQ, kEqMidGain, kEqHighFreq, kEqHighGain, kEqOutput,
        kPhOn, kPhRate, kPhDepth, kPhCenter, kPhFeedback, kPhStages, kPhMix,
        kChOn, kChSpeed, kChDepth, kChSpread, kChIntensity, kChMix,
        kDlOn, kDlTime, kDlSync, kDlDiv, kDlRatio, kDlHpf, kDlWidth, kDlFeedback, kDlDamp, kDlReso, kDlResoFreq, kDlMix,
        kNumParams
    };

    static mpc::PluginInfo makeInfo()
    {
        mpc::PluginInfo i;
        i.name = "Druid";
        i.vendor = "BIG1990";
        i.uniqueId = MPC_FOURCC('B', 'd', 'D', 'N');   // must match "uid" in plugin.json
        i.version = 1000;
        i.isInstrument = true;
        i.numInputs = 0;
        i.numOutputs = 2;
        return i;
    }

    Druid() : mpc::Plugin(makeInfo())
    {
        using namespace mpc;
        const std::vector<std::string> ranges = {"32'", "16'", "8'", "4'", "2'"};

        addParam(floatParam ("vol",     "Volume",       -40.0f, 6.0f, -3.0f, "dB", 1));    // param 0: master volume
        addParam(choiceParam("mode",    "Mode",         {"Poly", "Unison"}, 0));
        addParam(floatParam ("glide",   "Glide",        0.0f, 10.0f, 0.0f, "", 1));
        addParam(boolParam  ("legato",  "Legato",       true));
        addParam(floatParam ("detune",  "Unison Detune",0.0f, 50.0f, 10.0f, "ct", 0));
        addParam(floatParam ("spread",  "Stereo Spread",0.0f, 100.0f, 50.0f, "%", 0));
        addParam(intParam   ("bend",    "Bend Range",   0, 12, 2, "st"));
        addParam(floatParam ("drift",   "Drift",        0.0f, 100.0f, 35.0f, "%", 0));
        addParam(choiceParam("arange",  "A Range",      ranges, 2));
        addParam(choiceParam("awave",   "A Wave",       {"Saw", "Pulse", "Saw+Pls"}, 0));
        addParam(floatParam ("apw",     "A PW",         5.0f, 95.0f, 50.0f, "%", 0));
        addParam(choiceParam("brange",  "B Range",      ranges, 2));
        addParam(choiceParam("bwave",   "B Wave",       {"Saw", "Tri", "Pulse", "Saw+Tri"}, 0));
        addParam(floatParam ("bpw",     "B PW",         5.0f, 95.0f, 50.0f, "%", 0));
        addParam(intParam   ("bsemi",   "B Semitone",   -12, 12, 0, "st"));
        addParam(floatParam ("bfine",   "B Fine",       -100.0f, 100.0f, 5.0f, "ct", 0));
        addParam(boolParam  ("bkbd",    "B Keyboard",   true));
        addParam(boolParam  ("blow",    "B Low Freq",   false));
        addParam(boolParam  ("sync",    "Sync",         false));
        addParam(floatParam ("alvl",    "A Level",      0.0f, 100.0f, 100.0f, "%", 0));
        addParam(floatParam ("blvl",    "B Level",      0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("noise",   "Noise",        0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("pmenv",   "PM Filt Env",  0.0f, 100.0f, 0.0f, "%", 0, 0.6f));
        addParam(floatParam ("pmb",     "PM Osc B",     0.0f, 100.0f, 0.0f, "%", 0, 0.6f));
        addParam(boolParam  ("pmfa",    "PM > Freq A",  false));
        addParam(boolParam  ("pmpw",    "PM > PW A",    false));
        addParam(boolParam  ("pmflt",   "PM > Filter",  false));
        addParam(logParam   ("cutoff",  "Cutoff",       20.0f, 18000.0f, 3000.0f, "Hz", 0));
        addParam(floatParam ("reso",    "Resonance",    0.0f, 100.0f, 20.0f, "%", 0));
        addParam(floatParam ("envamt",  "Env Amount",   -100.0f, 100.0f, 40.0f, "%", 0));
        addParam(choiceParam("keyfol",  "Key Follow",   {"Off", "Half", "Full"}, 1));
        addParam(floatParam ("velsens", "Velocity",     0.0f, 100.0f, 40.0f, "%", 0));
        addParam(logParam   ("fatk",    "Filt Attack",  1.0f, 5000.0f, 5.0f, "ms", 0));
        addParam(logParam   ("fdec",    "Filt Decay",   1.0f, 5000.0f, 400.0f, "ms", 0));
        addParam(floatParam ("fsus",    "Filt Sustain", 0.0f, 100.0f, 30.0f, "%", 0));
        addParam(logParam   ("frel",    "Filt Release", 1.0f, 5000.0f, 300.0f, "ms", 0));
        addParam(logParam   ("aatk",    "Amp Attack",   1.0f, 5000.0f, 3.0f, "ms", 0));
        addParam(logParam   ("adec",    "Amp Decay",    1.0f, 5000.0f, 300.0f, "ms", 0));
        addParam(floatParam ("asus",    "Amp Sustain",  0.0f, 100.0f, 80.0f, "%", 0));
        addParam(logParam   ("arel",    "Amp Release",  1.0f, 5000.0f, 250.0f, "ms", 0));
        addParam(choiceParam("lfoshp",  "LFO Shape",    {"Tri", "Saw", "Square", "Random"}, 0));
        addParam(logParam   ("lforate", "LFO Rate",     0.1f, 30.0f, 5.0f, "Hz", 2));
        addParam(floatParam ("lfodly",  "LFO Delay",    0.0f, 3000.0f, 0.0f, "ms", 0, 0.5f));
        addParam(floatParam ("lfoamt",  "LFO Amount",   0.0f, 100.0f, 0.0f, "%", 0, 0.6f));
        addParam(floatParam ("whlamt",  "Wheel Amount", 0.0f, 100.0f, 50.0f, "%", 0, 0.6f));
        addParam(boolParam  ("wmfa",    "Mod > Freq A", true));
        addParam(boolParam  ("wmfb",    "Mod > Freq B", true));
        addParam(boolParam  ("wmpa",    "Mod > PW A",   false));
        addParam(boolParam  ("wmpb",    "Mod > PW B",   false));
        addParam(boolParam  ("wmflt",   "Mod > Filter", false));

        addParam(boolParam ("eqon",   "EQ On",          false));
        addParam(logParam  ("eqlf",   "EQ Low Freq",    20.0f, 1000.0f, 200.0f, "Hz", 0));
        addParam(floatParam("eqlg",   "EQ Low Gain",    -15.0f, 15.0f, 0.0f, "dB", 1));
        addParam(logParam  ("eqmf",   "EQ Mid Freq",    40.0f, 16000.0f, 1000.0f, "Hz", 0));
        addParam(logParam  ("eqmq",   "EQ Mid Q",       0.5f, 10.0f, 1.0f, "", 2));
        addParam(floatParam("eqmg",   "EQ Mid Gain",    -15.0f, 15.0f, 0.0f, "dB", 1));
        addParam(logParam  ("eqhf",   "EQ High Freq",   2000.0f, 20000.0f, 6000.0f, "Hz", 0));
        addParam(floatParam("eqhg",   "EQ High Gain",   -15.0f, 15.0f, 0.0f, "dB", 1));
        addParam(floatParam("eqout",  "EQ Output",      -20.0f, 20.0f, 0.0f, "dB", 1));
        addParam(boolParam ("phon",   "Phaser On",      false));
        addParam(logParam  ("phrate", "Phaser Rate",    0.05f, 5.0f, 0.5f, "Hz", 2));
        addParam(floatParam("phdep",  "Phaser Depth",   0.0f, 100.0f, 70.0f, "%", 0));
        addParam(logParam  ("phctr",  "Phaser Center",  100.0f, 5000.0f, 800.0f, "Hz", 0));
        addParam(floatParam("phfb",   "Phaser Feedback",-90.0f, 90.0f, 40.0f, "%", 0));
        addParam(choiceParam("phstg", "Phaser Stages",  {"2", "4", "6", "8", "12"}, 1));
        addParam(floatParam("phmix",  "Phaser Mix",     0.0f, 100.0f, 50.0f, "%", 0));
        addParam(boolParam ("chon",   "Chorus On",      false));
        addParam(logParam  ("chspd",  "Chorus Speed",   0.1f, 1.0f, 0.4f, "Hz", 2));
        addParam(floatParam("chdep",  "Chorus Depth",   0.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam("chspr",  "Chorus Spread",  0.0f, 100.0f, 60.0f, "%", 0));
        addParam(floatParam("chint",  "Chorus Intensity", 0.0f, 100.0f, 35.0f, "%", 0));
        addParam(floatParam("chmix",  "Chorus Mix",     0.0f, 100.0f, 50.0f, "%", 0));
        addParam(boolParam ("dlon",   "Delay On",       false));
        addParam(logParam  ("dltime", "Delay Time",     1.0f, 2000.0f, 350.0f, "ms", 0));
        addParam(boolParam ("dlsync", "Delay Sync",     false));
        addParam(choiceParam("dldiv", "Delay Division", divisionNames(), kDivisionEighth));
        addParam(floatParam("dlratio","Delay Ratio",    -50.0f, 50.0f, 0.0f, "%", 0));
        addParam(logParam  ("dlhpf",  "Delay HPF",      20.0f, 1000.0f, 100.0f, "Hz", 0));
        addParam(floatParam("dlwid",  "Delay Width",    0.0f, 100.0f, 50.0f, "%", 0));
        addParam(floatParam("dlfb",   "Delay Feedback", 0.0f, 100.0f, 35.0f, "%", 0));
        addParam(logParam  ("dldamp", "Delay Damp",     1000.0f, 20000.0f, 8000.0f, "Hz", 0));
        addParam(floatParam("dlreso", "Delay Reso",     0.0f, 100.0f, 0.0f, "%", 0));
        addParam(logParam  ("dlrf",   "Delay Reso Freq",100.0f, 10000.0f, 1000.0f, "Hz", 0));
        addParam(floatParam("dlmix",  "Delay Mix",      0.0f, 100.0f, 30.0f, "%", 0));

        if (numParams() != kNumParams) mpc::log("Druid: parameter count mismatch (%d vs %d)", numParams(), (int)kNumParams);

        auto program = [this](const char* name, std::initializer_list<std::pair<int, float>> overrides)
        {
            std::vector<float> v((size_t)numParams());
            for (int i = 0; i < numParams(); ++i) v[(size_t)i] = param(i).def;
            for (const auto& o : overrides) v[(size_t)o.first] = o.second;
            addProgram(name, std::move(v));
        };
#include "presets.inc"
    }

    // ----- lifecycle --------------------------------------------------------
    void prepare(double sampleRate, int /*maxBlockSize*/) override
    {
        sr_ = (float)sampleRate;
        for (auto& v : voices_)
        {
            v.lad.setSampleRate(sampleRate);
            v.fenv.setSampleRate(sampleRate); v.aenv.setSampleRate(sampleRate);
        }
        lfo_.setSampleRate(sampleRate);
        controllers_.prepare(sampleRate, 10.0f);
        volume_.setTime(10.0f, sampleRate);
        volume_.snap(dbToGain(get(kVolume)));
        fx_.prepare(sampleRate);
    }

    void reset() override
    {
        for (auto& v : voices_) { v.fenv.reset(); v.aenv.reset(); v.lad.reset(); v.note = -1; }
        for (auto& g : groups_) g = Group();
        stackN_ = 0; sustainDown_ = false;
        lfo_.reset(); controllers_.reset();
        volume_.snap(dbToGain(get(kVolume)));
        lastMode_ = -1;
        fx_.reset();
    }

    // ----- audio ------------------------------------------------------------
    void process(mpc::ProcessContext& ctx) override
    {
        ctx_ = &ctx;
        updateBlockSettings(ctx);

        float* L = ctx.outputs[0];
        float* R = ctx.numOutputs > 1 ? ctx.outputs[1] : ctx.outputs[0];
        std::memset(L, 0, sizeof(float) * (size_t)ctx.numFrames);
        if (R != L) std::memset(R, 0, sizeof(float) * (size_t)ctx.numFrames);

        int pos = 0;
        for (int e = 0; e < ctx.numMidiEvents; ++e)
        {
            const mpc::MidiEvent& ev = ctx.midi[e];
            if (ev.sampleOffset > pos) { render(L, R, pos, ev.sampleOffset); pos = ev.sampleOffset; }
            handleMidi(ev);
        }
        render(L, R, pos, ctx.numFrames);

        for (int i = 0; i < ctx.numFrames; ++i)
        {
            const float g = volume_.process();
            L[i] = softClip(L[i] * g);
            R[i] = softClip(R[i] * g);
        }
        if (R != L) fx_.process(L, R, ctx.numFrames, ctx.transport.bpm, readFx());
    }

private:
    static constexpr int kNumVoices = 5;
    static constexpr int kChunk = 64;
    static constexpr int kCtrlMask = 15;       // control-rate update every 16 samples
    static constexpr int kMaxHeld = 16;

    struct Voice
    {
        Osc o1, o2;
        Ladder lad;
        ADSR fenv, aenv;
        Smoother glide;                // MIDI note number (semitones)
        Xorshift32 rng{0x2545F491u};
        int note = -1;
        float velGain = 1.0f, detuneCt = 0.0f, gl = 0.7f, gr = 0.7f, gain = 1.0f;
        float lfoFade = 0.0f, o2last = 0.0f;
        float inc1 = 0.0f, inc2 = 0.0f, pw1 = 0.5f, pw2 = 0.5f, cutHz = 1000.0f;
        int ctrl = 0;
    };
    struct Group { int note = -1; int vel = 0; bool gate = false, sustained = false; uint32_t order = 0; };
    struct Held { int note = 0; int vel = 0; bool held = false; };

    struct Settings
    {
        int mode = 0, maskA = 1, maskB = 1, nv = 1, groups = 5;
        float ratioA = 1, ratioB = 1, semiB = 1, pwA = 0.5f, pwB = 0.5f;
        bool sync = false, legato = true, bKbd = true, bLow = false;
        float lA = 1, lB = 0, noise = 0, pmEnv = 0, pmB = 0; bool pmFreqA = false, pmPwA = false, pmFilter = false;
        float cutoff = 3000, reso = 0.2f, envAmt = 0.4f, keyFol = 0.5f, velSens = 0.4f;
        float lfoAmount = 0, wheelAmount = 0.5f; bool wmFA = true, wmFB = true, wmPA = false, wmPB = false, wmF = false;
        float lfoDelayMs = 0, detune = 10, spread = 0.5f, portaMs = 0, bendRange = 2, drift = 0.35f;
    } s_{};

    // ----- per-block settings -------------------------------------------------
    void updateBlockSettings(mpc::ProcessContext& ctx)
    {
        refreshMode();
        static const int maskA[3] = {1, 2, 3}, maskB[4] = {1, 4, 2, 5};
        s_.maskA = maskA[clamp(getInt(kAWave), 0, 2)]; s_.maskB = maskB[clamp(getInt(kBWave), 0, 3)];
        s_.ratioA = std::exp2((float)(getInt(kARange) - 2)); s_.ratioB = std::exp2((float)(getInt(kBRange) - 2));
        s_.semiB = (float)getInt(kBSemi) + get(kBFine) * 0.01f;
        s_.pwA = get(kAPW) * 0.01f; s_.pwB = get(kBPW) * 0.01f;
        s_.sync = getBool(kSync); s_.bKbd = getBool(kBKbd); s_.bLow = getBool(kBLow);
        s_.lA = get(kALevel) * 0.01f; s_.lB = get(kBLevel) * 0.01f; s_.noise = get(kNoise) * 0.01f;
        s_.pmEnv = get(kPmEnv) * 0.01f; s_.pmB = get(kPmB) * 0.01f;
        s_.pmFreqA = getBool(kPmFreqA); s_.pmPwA = getBool(kPmPwA); s_.pmFilter = getBool(kPmFilter);
        s_.cutoff = get(kCutoff); s_.reso = get(kReso) * 0.01f; s_.envAmt = get(kEnvAmt) * 0.01f;
        s_.keyFol = 0.5f * (float)getInt(kKeyFollow); s_.velSens = get(kVelSens) * 0.01f;
        s_.lfoAmount = get(kLfoAmount) * 0.01f; s_.wheelAmount = get(kWheelAmount) * 0.01f;
        s_.wmFA = getBool(kWmFreqA); s_.wmFB = getBool(kWmFreqB); s_.wmPA = getBool(kWmPwA); s_.wmPB = getBool(kWmPwB); s_.wmF = getBool(kWmFilter);
        s_.lfoDelayMs = get(kLfoDelay); s_.detune = get(kDetune); s_.spread = get(kSpread) * 0.01f; s_.drift = get(kDrift) * 0.01f;
        s_.portaMs = glideKnobToMs(get(kGlide));
        s_.bendRange = (float)getInt(kBendRange);

        volume_.setTarget(dbToGain(get(kVolume)));
        lfo_.setShape(1 + getInt(kLfoShape));
        lfo_.setFrequency(get(kLfoRate));

        const float fa = get(kFAttack), fd = get(kFDecay), fs = get(kFSustain) * 0.01f, fr = get(kFRelease);
        const float aa = get(kAAttack), ad = get(kADecay), as = get(kASustain) * 0.01f, ar = get(kARelease);
        for (auto& v : voices_)
        {
            v.aenv.set(aa, ad, as, ar); v.fenv.set(fa, fd, fs, fr);
            v.glide.setTime(s_.portaMs, ctx.sampleRate);
        }
    }

    void refreshMode()
    {
        const int mode = getInt(kMode);
        if (mode != lastMode_) { panic(); lastMode_ = mode; }
        s_.mode = mode;
        s_.nv = (mode == 0) ? 1 : 5;
        s_.groups = (mode == 0) ? 5 : 1;
        s_.legato = getBool(kLegato);
    }

    big::FxParams readFx() const
    {
        big::FxParams p;
        p.eqOn = getBool(kEqOn); p.eqLowF = get(kEqLowFreq); p.eqLowG = get(kEqLowGain); p.eqMidF = get(kEqMidFreq);
        p.eqMidQ = get(kEqMidQ); p.eqMidG = get(kEqMidGain); p.eqHighF = get(kEqHighFreq); p.eqHighG = get(kEqHighGain); p.eqOut = get(kEqOutput);
        static const int stg[5] = {2, 4, 6, 8, 12};
        p.phOn = getBool(kPhOn); p.phRate = get(kPhRate); p.phDepth = get(kPhDepth) * 0.01f; p.phCenter = get(kPhCenter);
        p.phFb = get(kPhFeedback) * 0.01f; p.phStages = stg[clamp(getInt(kPhStages), 0, 4)]; p.phMix = get(kPhMix) * 0.01f;
        p.chOn = getBool(kChOn); p.chSpeed = get(kChSpeed); p.chDepth = get(kChDepth) * 0.01f; p.chSpread = get(kChSpread) * 0.01f;
        p.chInt = get(kChIntensity) * 0.01f; p.chMix = get(kChMix) * 0.01f;
        p.dlOn = getBool(kDlOn); p.dlSync = getBool(kDlSync); p.dlTimeMs = get(kDlTime); p.dlDiv = getInt(kDlDiv);
        p.dlRatio = get(kDlRatio) * 0.01f; p.dlHpf = get(kDlHpf); p.dlWidth = get(kDlWidth) * 0.01f; p.dlFb = get(kDlFeedback) * 0.01f;
        p.dlDamp = get(kDlDamp); p.dlReso = get(kDlReso) * 0.01f; p.dlResoF = get(kDlResoFreq); p.dlMix = get(kDlMix) * 0.01f;
        return p;
    }

    // ----- MIDI -------------------------------------------------------------
    void handleMidi(const mpc::MidiEvent& ev)
    {
        if (ev.isNoteOn()) { if (s_.groups > 1) polyNoteOn(ev.note(), ev.velocity()); else monoNoteOn(ev.note(), ev.velocity()); }
        else if (ev.isNoteOff()) { if (s_.groups > 1) polyNoteOff(ev.note()); else monoNoteOff(ev.note()); }
        else if (ev.isProgramChange()) selectProgram(ev.data[1]);
        else if (ev.isAllNotesOff()) panic();
        else if (ev.isController() && ev.controller() == kPresetCC) selectProgram(ev.controllerValue());
        else if (ev.isController() && ev.controller() == cc::Sustain)
        {
            controllers_.handle(ev);
            const bool down = ev.controllerValue() >= 64;
            sustainDown_ = down;
            if (!down) pedalUp();
        }
        else if (ev.isPitchBend()) bendSemis_ = (float)ev.pitchBend() / 8192.0f * s_.bendRange;
        else controllers_.handle(ev);
    }

    // Apply a built-in program from the audio thread (Plugin::setProgram would also schedule a reset()).
    void selectProgram(int index)
    {
        if (index < 0 || index >= (int)programs_.size()) return;
        currentProgram_ = index;
        const mpc::Program& p = programs_[(size_t)index];
        for (int k = 0; k < numParams() && k < (int)p.plainValues.size(); ++k) set(k, p.plainValues[(size_t)k]);
        refreshMode();
        if (ctx_) updateBlockSettings(*ctx_);
    }

    void panic()
    {
        for (auto& v : voices_) { v.fenv.noteOff(); v.aenv.noteOff(); }
        for (auto& g : groups_) { g.gate = false; g.sustained = false; }
        stackN_ = 0; sustainDown_ = false;
    }

    void releaseGroup(int g)
    {
        for (int k = 0; k < s_.nv; ++k) { Voice& v = voices_[g * s_.nv + k]; v.fenv.noteOff(); v.aenv.noteOff(); }
        groups_[g].gate = false; groups_[g].sustained = false;
    }

    bool groupSounding(int g) const
    {
        for (int k = 0; k < s_.nv; ++k) if (voices_[g * s_.nv + k].aenv.isActive()) return true;
        return false;
    }

    static float driftFor(int voiceIndex)
    {
        static const float d[8] = {-2.1f, 1.7f, -0.9f, 2.6f, -1.4f, 0.8f, 2.2f, -2.7f};
        return d[voiceIndex & 7];
    }

    // Start (or retrigger) every voice of group g on `note`.
    void startGroup(int g, int note, int vel, bool glideFromRinging)
    {
        Group& gr = groups_[g];
        gr.note = note; gr.vel = vel; gr.gate = true; gr.sustained = false; gr.order = ++counter_;
        const int nv = s_.nv;
        const float velGain = lerp(1.0f, (float)vel / 127.0f, s_.velSens);
        for (int k = 0; k < nv; ++k)
        {
            Voice& v = voices_[g * nv + k];
            const bool ringing = v.aenv.isActive();
            if (s_.mode == 0) v.detuneCt = driftFor(g * nv + k) * s_.drift;
            else v.detuneCt = ((float)k / (float)(nv - 1) * 2.0f - 1.0f) * s_.detune + driftFor(k) * s_.drift;
            float pan = 0.0f;
            if (s_.mode == 0) pan = clamp((note - 60) / 36.0f, -1.0f, 1.0f) * s_.spread * 0.6f;
            else pan = ((float)k / (float)(nv - 1) * 2.0f - 1.0f) * s_.spread * 0.9f;
            equalPowerPan(pan, v.gl, v.gr);
            v.gain = 1.0f / std::sqrt((float)nv);
            v.velGain = velGain;
            if (glideFromRinging && ringing && s_.portaMs > 0.0f) v.glide.setTarget((float)note); else v.glide.snap((float)note);
            if (!ringing) { v.o1.ph = 0.0f; v.o2.ph = (s_.mode >= 1) ? std::fmod(0.137f * (float)(k + 1), 1.0f) : 0.0f; v.lad.reset(); v.o2last = 0.0f; }
            v.note = note;
            v.fenv.noteOn(); v.aenv.noteOn();
            v.lfoFade = 0.0f; v.ctrl = 0;
        }
    }

    // ----- poly / dual allocation ---------------------------------------------
    void polyNoteOn(int note, int vel)
    {
        int g = -1;
        for (int i = 0; i < s_.groups; ++i) if (groups_[i].note == note && (groups_[i].gate || groupSounding(i))) { g = i; break; }
        if (g < 0) for (int i = 0; i < s_.groups; ++i) if (!groups_[i].gate && !groupSounding(i)) { g = i; break; }
        if (g < 0) { uint32_t best = 0xFFFFFFFFu; for (int i = 0; i < s_.groups; ++i) if (!groups_[i].gate && groups_[i].order < best) { best = groups_[i].order; g = i; } }
        if (g < 0) { uint32_t best = 0xFFFFFFFFu; for (int i = 0; i < s_.groups; ++i) if (groups_[i].order < best) { best = groups_[i].order; g = i; } }
        if (g < 0) g = 0;
        startGroup(g, note, vel, false);
    }

    void polyNoteOff(int note)
    {
        for (int i = 0; i < s_.groups; ++i)
            if (groups_[i].gate && groups_[i].note == note)
            {
                if (sustainDown_) { groups_[i].sustained = true; groups_[i].gate = false; }
                else releaseGroup(i);
            }
    }

    // ----- solo / unison (one group, note stack, last-note priority) -------------
    void monoNoteOn(int note, int vel)
    {
        removeHeld(note);
        if (stackN_ == kMaxHeld) { for (int i = 1; i < kMaxHeld; ++i) stack_[i - 1] = stack_[i]; --stackN_; }
        stack_[stackN_++] = Held{note, vel, true};
        monoRetarget(true);
    }
    void monoNoteOff(int note)
    {
        for (int i = 0; i < stackN_; ++i)
            if (stack_[i].note == note && stack_[i].held)
            {
                if (sustainDown_) stack_[i].held = false; else removeAt(i);
                break;
            }
        monoRetarget(false);
    }
    void removeAt(int i) { for (int k = i + 1; k < stackN_; ++k) stack_[k - 1] = stack_[k]; --stackN_; }
    void removeHeld(int note) { for (int i = 0; i < stackN_; ++i) if (stack_[i].note == note) { removeAt(i); return; } }

    void pedalUp()
    {
        if (s_.groups > 1) { for (int i = 0; i < s_.groups; ++i) if (groups_[i].sustained) releaseGroup(i); }
        else { for (int i = stackN_ - 1; i >= 0; --i) if (!stack_[i].held) removeAt(i); monoRetarget(false); }
    }

    void monoRetarget(bool newPress)
    {
        Group& g = groups_[0];
        if (stackN_ == 0) { if (g.gate) releaseGroup(0); return; }
        const Held& t = stack_[stackN_ - 1];
        if (!g.gate) { startGroup(0, t.note, t.vel, true); return; }
        const bool changed = (t.note != g.note);
        if (changed)
        {
            g.note = t.note;
            for (int k = 0; k < s_.nv; ++k)
            {
                Voice& v = voices_[k];
                if (s_.portaMs > 0.0f) v.glide.setTarget((float)t.note); else v.glide.snap((float)t.note);
                v.note = t.note;
            }
        }
        if (!s_.legato && (newPress || changed))
            for (int k = 0; k < s_.nv; ++k) { Voice& v = voices_[k]; v.fenv.noteOn(); v.aenv.noteOn(); v.lfoFade = 0.0f; v.ctrl = 0; }
    }

    // ----- render -----------------------------------------------------------
    void render(float* L, float* R, int from, int to)
    {
        while (from < to)
        {
            const int n = (to - from) < kChunk ? (to - from) : kChunk;
            for (int i = 0; i < n; ++i) { controllers_.tick(); lfoBuf_[i] = lfo_.process(); }
            const float wheel = controllers_.modWheel();
            const float modAmt = clamp(s_.lfoAmount + s_.wheelAmount * wheel, 0.0f, 1.5f);
            for (int vi = 0; vi < kNumVoices; ++vi)
            {
                Voice& v = voices_[vi];
                if (!v.aenv.isActive()) continue;
                renderVoice(v, L + from, (L == R) ? nullptr : R + from, n, modAmt);
            }
            from += n;
        }
    }

    void renderVoice(Voice& v, float* L, float* R, int n, float modAmt)
    {
        const float fadeInc = s_.lfoDelayMs > 0.0f ? 1000.0f / (s_.lfoDelayMs * sr_) : 1.0f;
        const bool audioFilt = s_.pmFilter && s_.pmB > 0.0f && s_.lB >= 0.0f;
        const int ctrlMask = audioFilt ? 3 : kCtrlMask;
        for (int i = 0; i < n; ++i)
        {
            const float fe = v.fenv.process(), ae = v.aenv.process();
            v.lfoFade = std::min(1.0f, v.lfoFade + fadeInc);
            const float lfo = lfoBuf_[i] * (s_.lfoDelayMs > 0.0f ? v.lfoFade : 1.0f) * modAmt;

            if ((v.ctrl++ & ctrlMask) == 0)
            {
                const float note = v.glide.value() + v.detuneCt * 0.01f;
                const float common = note + bendSemis_;
                float semA = common + (s_.wmFA ? lfo * 6.0f : 0.0f) + (s_.pmFreqA ? s_.pmEnv * fe * 12.0f : 0.0f);
                v.inc1 = midiToHz(semA) * s_.ratioA / sr_;
                if (s_.bLow) v.inc2 = 0.5f * std::exp2((s_.semiB + 12.0f) * 0.25f) / sr_;
                else
                {
                    const float base = s_.bKbd ? common : (48.0f + bendSemis_ * 0.0f);
                    v.inc2 = midiToHz(base + (s_.wmFB ? lfo * 6.0f : 0.0f) + s_.semiB) * s_.ratioB / sr_;
                }
                v.pw1 = clamp(s_.pwA + (s_.wmPA ? lfo * 0.45f : 0.0f) + (s_.pmPwA ? s_.pmEnv * fe * 0.45f : 0.0f), 0.05f, 0.95f);
                v.pw2 = clamp(s_.pwB + (s_.wmPB ? lfo * 0.45f : 0.0f), 0.05f, 0.95f);
                float oct = s_.envAmt * fe * 6.0f + (s_.wmF ? lfo * 3.0f : 0.0f) + (s_.pmFilter ? s_.pmEnv * fe * 6.0f : 0.0f)
                          + s_.keyFol * (v.glide.value() - 60.0f) / 12.0f;
                if (audioFilt) oct += s_.pmB * v.o2last * 3.0f;
                v.cutHz = s_.cutoff * std::exp2(clamp(oct, -10.0f, 10.0f));
                v.lad.set(v.cutHz, s_.reso);
            }
            v.glide.process();

            bool wrapped = false; float frac = 0.0f;
            const bool needA = s_.lA > 0.0f || s_.sync;
            float y1 = 0.0f, y2 = 0.0f;
            const float fmA = 1.0f + s_.pmB * v.o2last * (s_.pmFreqA ? 1.5f : 0.0f);
            float pwA = v.pw1; if (s_.pmPwA) pwA = clamp(pwA + s_.pmB * v.o2last * 0.4f, 0.05f, 0.95f);
            if (needA)
            {
                y1 = v.o1.tickMask(v.inc1 * fmA, s_.maskA, pwA, wrapped, frac);
                if (s_.sync && wrapped) v.o2.ph = frac * v.inc2;
            }
            if (s_.lB > 0.0f || s_.pmB > 0.0f || s_.bLow) { bool w2; float f2; y2 = v.o2.tickMask(v.inc2, s_.maskB, v.pw2, w2, f2); v.o2last = y2; }
            float x = (y1 * s_.lA + (s_.bLow ? 0.0f : y2 * s_.lB) + (s_.noise > 0.0f ? v.rng.nextBipolar() * s_.noise : 0.0f)) * 0.5f;
            x = v.lad.process(x);

            const float amp = ae * v.velGain * v.gain;
            const float o = x * amp * 1.6f;
            L[i] += o * v.gl;
            if (R) R[i] += o * v.gr;
        }
    }

    // ----- state ------------------------------------------------------------
    Voice voices_[kNumVoices];
    Group groups_[kNumVoices];
    Held stack_[kMaxHeld];
    int stackN_ = 0;
    bool sustainDown_ = false;
    int lastMode_ = -1;
    uint32_t counter_ = 0;
    float bendSemis_ = 0.0f;
    float sr_ = 44100.0f;
    LFO lfo_;
    MidiControllers controllers_;
    Smoother volume_;
    float lfoBuf_[kChunk] = {0};
    big::FxChain fx_;
    mpc::ProcessContext* ctx_ = nullptr;
};

MPC_PLUGIN_ENTRY(Druid)
