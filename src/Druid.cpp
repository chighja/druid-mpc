// Druid.cpp - a Prophet-style 8-voice analog polysynth for the MPC, by BIG1990.
//
// SPDX-License-Identifier: GPL-3.0-or-later
//
// Druid 3 runs on the Profit-08 engine (sd88me/mpc-vst-profit8, GPL-3): 8 voices, two analog oscillators, 4-pole ladder with
// the engine's analog modelling, 4 LFOs, 3 envelopes. Druid's own parameters (unchanged order, so saved projects still load)
// are translated into the engine's 384-byte program (layer A) on every change; Druid's chorus and phaser follow the engine.
// The original (2.x) Druid voice engine was MIT; see README.
#include <cstring>
#include <cmath>
#include <algorithm>
#include "mpc_plugin.h"
#include "dsp/math.h"
#include "dsp/smoother.h"
#include "big_modfx.h"
#include "engine.h"
#include <string>
#include "patches.inc"   // kRaw[][384]: the original programs, kNumRaw of them

namespace {
static inline float dbToG(float db) { return std::pow(10.0f, db / 20.0f); }
static inline int ci(float v, int lo, int hi) { int x = (int)std::lround(v); return x < lo ? lo : x > hi ? hi : x; }
// Inverse of the engine's tables (curves.c): seconds -> index.
static int envIdx(float ms)
{
    static const float bp[][2] = {{0,0},{50,500},{55,700},{60,1000},{67,1700},{73,2400},{76,2700},{80,3100},{117,10700},{127,14500}};
    if (ms <= 1.0f) return 0;
    for (int i = 1; i < 10; ++i) if (ms <= bp[i][1])
        return ci(bp[i-1][0] + (ms - bp[i-1][1]) * (bp[i][0] - bp[i-1][0]) / (bp[i][1] - bp[i-1][1]), 0, 127);
    return 127;
}
static int lfoIdx(float hz)
{
    static const float bp[][2] = {{0,0.0333f},{1,0.04f},{13,0.16f},{20,0.4f},{31,1.0f},{46,2.0f},{76,5.0f},{86,7.0f},{89,7.7f}};
    if (hz < 8.1757989f) { for (int i = 1; i < 9; ++i) if (hz <= bp[i][1]) return ci(bp[i-1][0] + (hz - bp[i-1][1]) * (bp[i][0] - bp[i-1][0]) / (bp[i][1] - bp[i-1][1]), 0, 89); return 89; }
    return ci(90 + 12.0f * std::log2(hz / 8.1757989f), 90, 166);
}
} // namespace

class Druid : public mpc::Plugin
{
public:
    // [P] Parameter order is permanent (host automation and saved projects use the index).
    enum Params
    {
        kVolume, kMode, kGlide, kLegato, kDetune, kSpread, kBendRange, kDrift,
        kARange, kAWave, kAPW, kBRange, kBWave, kBPW, kBSemi, kBFine, kBKbd, kSync,
        kALevel, kBLevel, kNoise,
        kPmEnv, kPmFreqA, kPmPwA, kPmFilter,
        kCutoff, kReso, kEnvAmt, kKeyFollow, kVelSens,
        kFAttack, kFDecay, kFSustain, kFRelease, kAAttack, kADecay, kASustain, kARelease,
        kLfoShape, kLfoRate, kLfoAmount, kWheelAmount, kWmFreqA, kWmFreqB, kWmPwA, kWmPwB, kWmFilter,
        kFilterVel, kFilterMode, kEnvInvert,
        kPhOn, kPhRate, kPhDepth, kPhCenter, kPhFeedback, kPhStages, kPhMix,
        kChOn, kChSpeed, kChDepth, kChSpread, kChIntensity, kChMix,
        kPriority,
        kNumParams
    };

    static mpc::PluginInfo makeInfo()
    {
        mpc::PluginInfo i;
        i.name = "Druid"; i.vendor = "BIG1990";
        i.uniqueId = MPC_FOURCC('B', 'd', 'D', 'N');
        i.version = 3000; i.isInstrument = true; i.numInputs = 0; i.numOutputs = 2;
        return i;
    }

    Druid() : mpc::Plugin(makeInfo())
    {
        using namespace mpc;
        const std::vector<std::string> ranges = {"32'", "16'", "8'", "4'", "2'"};

        addParam(floatParam ("vol",     "Volume",       -40.0f, 24.0f, -3.0f, "dB", 1));    // param 0: master volume
        addParam(choiceParam("mode",    "Mode",         {"Poly", "Unison"}, 0));
        addParam(floatParam ("glide",   "Glide",        0.0f, 10.0f, 0.0f, "", 1));
        addParam(boolParam  ("legato",  "Legato",       true));
        addParam(floatParam ("detune",  "Unison Detune",0.0f, 50.0f, 10.0f, "ct", 0));
        addParam(floatParam ("spread",  "Stereo Spread",0.0f, 100.0f, 0.0f, "%", 0));
        addParam(intParam   ("bend",    "Bend Range",   0, 12, 4, "st"));
        addParam(floatParam ("drift",   "Drift",        0.0f, 100.0f, 40.0f, "%", 0));
        addParam(choiceParam("arange",  "A Range",      ranges, 2));
        addParam(choiceParam("awave",   "A Wave",       {"Saw", "Pulse", "Saw+Pls"}, 0));
        addParam(floatParam ("apw",     "A PW",         5.0f, 95.0f, 50.0f, "%", 0));
        addParam(choiceParam("brange",  "B Range",      ranges, 2));
        addParam(choiceParam("bwave",   "B Wave",       {"Saw", "Tri", "Pulse", "Saw+Tri"}, 0));
        addParam(floatParam ("bpw",     "B PW",         5.0f, 95.0f, 50.0f, "%", 0));
        addParam(intParam   ("bsemi",   "B Semitone",   -12, 12, 0, "st"));
        addParam(floatParam ("bfine",   "B Fine",       -100.0f, 100.0f, 1.0f, "ct", 0));
        addParam(boolParam  ("bkbd",    "B Keyboard",   true));
        addParam(boolParam  ("sync",    "Sync",         false));
        addParam(floatParam ("alvl",    "A Level",      0.0f, 100.0f, 100.0f, "%", 0));
        addParam(floatParam ("blvl",    "B Level",      0.0f, 100.0f, 100.0f, "%", 0));
        addParam(floatParam ("noise",   "Noise",        0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("pmenv",   "PM Filt Env",  0.0f, 100.0f, 0.0f, "%", 0, 0.6f));
        addParam(boolParam  ("pmfa",    "PM > Freq A",  false));
        addParam(boolParam  ("pmpw",    "PM > PW A",    false));
        addParam(boolParam  ("pmflt",   "PM > Filter",  false));
        addParam(logParam   ("cutoff",  "Cutoff",       20.0f, 18000.0f, 18000.0f, "Hz", 0));
        addParam(floatParam ("reso",    "Resonance",    0.0f, 100.0f, 0.0f, "%", 0));
        addParam(floatParam ("envamt",  "Env Amount",   -100.0f, 100.0f, 0.0f, "%", 0));
        addParam(choiceParam("keyfol",  "Key Follow",   {"Off", "Half", "Full"}, 0));
        addParam(floatParam ("velsens", "Velocity",     0.0f, 100.0f, 0.0f, "%", 0));
        addParam(logParam   ("fatk",    "Filt Attack",  1.0f, 5000.0f, 1.0f, "ms", 0));
        addParam(logParam   ("fdec",    "Filt Decay",   1.0f, 5000.0f, 1.0f, "ms", 0));
        addParam(floatParam ("fsus",    "Filt Sustain", 0.0f, 100.0f, 0.0f, "%", 0));
        addParam(logParam   ("frel",    "Filt Release", 1.0f, 5000.0f, 1.0f, "ms", 0));
        addParam(logParam   ("aatk",    "Amp Attack",   1.0f, 5000.0f, 1.0f, "ms", 0));
        addParam(logParam   ("adec",    "Amp Decay",    1.0f, 5000.0f, 1400.0f, "ms", 0));
        addParam(floatParam ("asus",    "Amp Sustain",  0.0f, 100.0f, 50.0f, "%", 0));
        addParam(logParam   ("arel",    "Amp Release",  1.0f, 5000.0f, 1400.0f, "ms", 0));
        addParam(choiceParam("lfoshp",  "LFO Shape",    {"Tri", "Saw", "Square", "Random"}, 0));
        addParam(logParam   ("lforate", "LFO Rate",     0.1f, 30.0f, 5.0f, "Hz", 2));
        addParam(floatParam ("lfoamt",  "LFO Amount",   0.0f, 100.0f, 0.0f, "%", 0, 0.6f));
        addParam(floatParam ("whlamt",  "Wheel Amount", 0.0f, 100.0f, 50.0f, "%", 0, 0.6f));
        addParam(boolParam  ("wmfa",    "Mod > Freq A", true));
        addParam(boolParam  ("wmfb",    "Mod > Freq B", true));
        addParam(boolParam  ("wmpa",    "Mod > PW A",   false));
        addParam(boolParam  ("wmpb",    "Mod > PW B",   false));
        addParam(boolParam  ("wmflt",   "Mod > Filter", false));
        addParam(floatParam ("fvel",    "Vel > Filter", 0.0f, 100.0f, 0.0f, "%", 0));
        addParam(choiceParam("fmode",   "Filter Mode",  {"Low-pass", "Band-pass"}, 0));
        addParam(boolParam  ("envinv",  "Env Invert",   false));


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
        addParam(choiceParam("priority","Note Priority", {"Low", "High", "Last"}, 2));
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
    ~Druid() override { if (eng_ && h_) eng_->destroy(h_); }

    void prepare(double sampleRate, int) override
    {
        fx_.prepare(sampleRate);
        lim_.prepare(sampleRate, 0.85f);
        volume_.setTime(10.0f, sampleRate);
        volume_.snap(dbToG(get(kVolume)));
        ensureEngine();
    }

    void reset() override
    {
        fx_.reset(); lim_.reset();
        if (h_) { const uint8_t m[3] = {0xB0, 123, 0}; eng_->midi(h_, m, 3); }
        volume_.snap(dbToG(get(kVolume)));
    }

    // The engine's own program (state string) is saved with the project, so a loaded patch and its edits come back as they were.
    void saveExtraState(std::vector<uint8_t>& out) override
    {
        if (!h_) return;
        char buf[4096];
        const int n = eng_->get_param(h_, "state", buf, (int)sizeof buf);
        if (n > 0) out.insert(out.end(), (const uint8_t*)buf, (const uint8_t*)buf + std::strlen(buf));
    }
    void loadExtraState(const uint8_t* data, size_t size) override
    {
        pendingState_.assign((const char*)data, size);
        if (h_) applyPendingState();
    }

    // output level trim so this plugin sits level with the rest of the BIG1990 set (-2.9 dB)

    float levelTrim() const override { return 0.71614f; }

    void process(mpc::ProcessContext& ctx) override
    {
        ensureEngine();
        const mpc::Transport& tr = ctx.transport;
        if (tr.valid && tr.tempoValid && tr.bpm > 0 && tr.bpm != lastBpm_)
        { lastBpm_ = tr.bpm; char b[32]; snprintf(b, sizeof b, "%.3f", tr.bpm); eng_->set_param(h_, "lfo_bpm", b); }
        const int playing = tr.valid && tr.playing ? 1 : 0;
        if (playing != lastPlaying_) { lastPlaying_ = playing; eng_->set_param(h_, "transport", playing ? "1" : "0"); }

        const int cp = currentProgram();
        if (cp != lastProgram_) { lastProgram_ = cp; loadRaw(cp); }
        else pushDirty();
        volume_.setTarget(dbToG(get(kVolume)));

        float* L = ctx.outputs[0];
        float* R = ctx.numOutputs > 1 ? ctx.outputs[1] : ctx.outputs[0];
        int pos = 0;
        for (int e = 0; e < ctx.numMidiEvents; ++e)
        {
            const mpc::MidiEvent& ev = ctx.midi[e];
            if (ev.sampleOffset > pos) { render(L, R, pos, ev.sampleOffset); pos = ev.sampleOffset; }
            midi(ev);
        }
        render(L, R, pos, ctx.numFrames);
        for (int i = 0; i < ctx.numFrames; ++i)
        {
            const float g = volume_.process();
            float l = L[i] * g, r = (R != L) ? R[i] * g : l;
            lim_.process(l, r);
            L[i] = std::tanh(l);
            if (R != L) R[i] = std::tanh(r);
        }
        if (R != L) fx_.process(L, R, ctx.numFrames, readFx());
    }

private:
    const mpc_engine_t* eng_ = nullptr;
    void* h_ = nullptr;
    float cache_[kNumParams];
    mpc::dsp::Smoother volume_;
    big::ModFx fx_;
    big::BusLimiter lim_;
    int16_t buf_[256];
    std::string pendingState_;
    int lastProgram_ = -1, lastPlaying_ = -1;
    double lastBpm_ = 0;

    void ensureEngine()
    {
        if (h_) return;
        eng_ = mpc_engine();
        h_ = eng_->create(nullptr);
        eng_->set_param(h_, "quality", "0");
        for (auto& c : cache_) c = get((int)(&c - cache_));
        if (!pendingState_.empty()) applyPendingState();
    }
    void syncCache() { for (int i = 0; i < kNumParams; ++i) cache_[i] = get(i); }
    void applyPendingState()
    {
        eng_->set_param(h_, "state", pendingState_.c_str());
        pendingState_.clear();
        lastProgram_ = currentProgram();
        syncCache();
    }

    // A preset is the original 384-byte program, loaded into the engine as it is (both layers, LFOs, mod matrix, sequencer, arp).
    void loadRaw(int prog)
    {
        if (prog < 0 || prog >= kNumRaw) { syncCache(); return; }
        static const char* hx = "0123456789abcdef";
        std::string s = "P8A 0 0 0 ";
        for (int i = 0; i < 384; ++i) { s += hx[kRaw[prog][i] >> 4]; s += hx[kRaw[prog][i] & 15]; }
        eng_->set_param(h_, "state", s.c_str());
        syncCache();
    }

    void render(float* L, float* R, int from, int to)
    {
        while (from < to)
        {
            const int n = std::min(128, to - from);
            eng_->render(h_, buf_, n);
            for (int i = 0; i < n; ++i)
            {
                L[from + i] = buf_[2 * i] * (1.0f / 32768.0f);
                if (R != L) R[from + i] = buf_[2 * i + 1] * (1.0f / 32768.0f);
            }
            from += n;
        }
    }

    void midi(const mpc::MidiEvent& ev)
    {
        const uint8_t st = ev.data[0] & 0xF0;
        if (st == 0xC0) return;                                   // programs are chosen from the MPC's preset list, not the engine's banks
        if (st == 0xB0 && (ev.data[1] == 0 || ev.data[1] == 32)) return;
        uint8_t m[3] = {ev.data[0], ev.data[1], ev.data[2]};
        eng_->midi(h_, m, 3);
    }

    big::ModFxParams readFx() const
    {
        big::ModFxParams p;
        static const int stg[5] = {2, 4, 6, 8, 12};
        p.phOn = getBool(kPhOn); p.phRate = get(kPhRate); p.phDepth = get(kPhDepth) * 0.01f; p.phCenter = get(kPhCenter);
        p.phFb = get(kPhFeedback) * 0.01f; p.phStages = stg[mpc::clamp(getInt(kPhStages), 0, 4)]; p.phMix = get(kPhMix) * 0.01f;
        p.chOn = getBool(kChOn); p.chSpeed = get(kChSpeed); p.chDepth = get(kChDepth) * 0.01f; p.chSpread = get(kChSpread) * 0.01f;
        p.chInt = get(kChIntensity) * 0.01f; p.chMix = get(kChMix) * 0.01f;
        return p;
    }

    // ----- Druid control -> engine keys. Only the controls that moved are sent, so a loaded patch keeps everything else. -------
    void setKey(const char* k, int v) { char b[16]; snprintf(b, sizeof b, "%d", v); eng_->set_param(h_, k, b); }

    void pushDirty()
    {
        for (int i = 0; i < kNumParams; ++i)
            if (get(i) != cache_[i]) { cache_[i] = get(i); applyParam(i); }
    }

    void applyOsc1()
    {
        const int w = getInt(kAWave), pulse = 4 + ci(get(kAPW) * 0.99f, 0, 99);
        setKey("osc1_freq", ci(24 + 12 * (getInt(kARange) - 2), 0, 120));
        setKey("osc1_shape", w == 0 ? 1 : pulse);
    }
    void applyOsc2()
    {
        const int w = getInt(kBWave), pulse = 4 + ci(get(kBPW) * 0.99f, 0, 99);
        setKey("osc2_freq", ci(24 + 12 * (getInt(kBRange) - 2) + getInt(kBSemi), 0, 120));
        setKey("osc2_fine", ci(50 + std::max(-50.0f, std::min(50.0f, get(kBFine))), 0, 100));
        setKey("osc2_shape", w == 0 ? 1 : w == 1 ? 2 : w == 2 ? pulse : 3);
        setKey("osc2_key", getBool(kBKbd) ? 1 : 0);
    }
    void applyMix()
    {
        const float a = get(kALevel), b = get(kBLevel), tot = std::max(a + b, 1.0f);
        setKey("osc_mix", ci(127.0f * b / tot, 0, 127));
    }
    void applyVoice()
    {
        const bool uni = getInt(kMode) == 1, leg = getBool(kLegato);
        const float det = get(kDetune);
        setKey("unison", uni ? 1 : 0);
        setKey("unison_mode", det < 3.0f ? 1 : det < 15.0f ? 2 : det < 30.0f ? 3 : 4);
        setKey("key_mode", 2 * ci(getInt(kPriority), 0, 2) + (leg ? 0 : 1)); // 0 Low, 1 High, 2 Last; Legato = no retrigger
        setKey("glide_mode", leg ? 1 : 0);
        const int gl = ci(get(kGlide) * 14.0f, 0, 127);
        setKey("osc1_glide", gl); setKey("osc2_glide", gl);
    }
    void applyFenv()
    {
        const float sign = getBool(kEnvInvert) ? -1.0f : 1.0f;
        setKey("fenv_amt", ci(127.0f + sign * get(kEnvAmt) * 0.01f * 55.8f, 0, 254));
        setKey("fenv_a", envIdx(get(kFAttack))); setKey("fenv_d", envIdx(get(kFDecay)));
        setKey("fenv_s", ci(get(kFSustain) * 1.27f, 0, 127)); setKey("fenv_r", envIdx(get(kFRelease)));
    }
    void applyAenv()
    {
        setKey("aenv_a", envIdx(get(kAAttack))); setKey("aenv_d", envIdx(get(kADecay)));
        setKey("aenv_s", ci(get(kASustain) * 1.27f, 0, 127)); setKey("aenv_r", envIdx(get(kARelease)));
    }
    void applyLfo()
    {
        static const int shp[4] = {0, 2, 3, 4};
        const int lf = lfoIdx(get(kLfoRate)), ls = shp[mpc::clamp(getInt(kLfoShape), 0, 3)];
        const bool fa = getBool(kWmFreqA), fb = getBool(kWmFreqB), pa = getBool(kWmPwA), pb = getBool(kWmPwB), fl = getBool(kWmFilter);
        const int d1 = (fa && fb) ? 3 : fa ? 1 : fb ? 2 : (pa && pb) ? 8 : pa ? 6 : pb ? 7 : 0;
        const int amt = ci(get(kLfoAmount) * 1.27f * 0.5f, 0, 127);
        setKey("lfo1_freq", lf); setKey("lfo1_shape", ls); setKey("lfo1_dest", d1); setKey("lfo1_amt", d1 ? amt : 0);
        setKey("lfo2_freq", lf); setKey("lfo2_shape", ls); setKey("lfo2_dest", fl ? 9 : 0); setKey("lfo2_amt", fl ? amt : 0);
    }
    void applyPm()
    {
        const int pd = getBool(kPmFreqA) ? 1 : getBool(kPmPwA) ? 6 : getBool(kPmFilter) ? 9 : 0;
        setKey("env3_dest", pd); setKey("env3_amt", ci(127.0f + get(kPmEnv) * 0.01f * 60.0f, 0, 254));
        setKey("env3_a", envIdx(get(kFAttack))); setKey("env3_d", envIdx(get(kFDecay)));
        setKey("env3_s", 0); setKey("env3_r", envIdx(get(kFRelease)));
    }

    void applyParam(int i)
    {
        switch (i)
        {
            case kMode: case kDetune: case kLegato: case kGlide: case kPriority: applyVoice(); break;
            case kSpread: setKey("spread", ci(get(kSpread) * 1.27f, 0, 127)); break;
            case kBendRange: setKey("bend_range", getInt(kBendRange)); break;
            case kDrift: setKey("slop", ci(get(kDrift) * 0.05f, 0, 5)); break;
            case kARange: case kAWave: case kAPW: applyOsc1(); break;
            case kBRange: case kBWave: case kBPW: case kBSemi: case kBFine: case kBKbd: applyOsc2(); break;
            case kSync: setKey("sync", getBool(kSync) ? 1 : 0); break;
            case kALevel: case kBLevel: applyMix(); break;
            case kNoise: setKey("noise", ci(get(kNoise) * 1.27f, 0, 127)); break;
            case kCutoff: setKey("lpf_freq", ci(12.0f * std::log2(std::max(20.0f, get(kCutoff)) / 16.351598f), 0, 164)); break;
            case kReso: setKey("lpf_res", ci(get(kReso) * 1.27f, 0, 127)); break;
            case kKeyFollow: { static const int kf[3] = {0, 32, 64}; setKey("lpf_key", kf[mpc::clamp(getInt(kKeyFollow), 0, 2)]); break; }
            case kFilterMode: setKey("poles", getInt(kFilterMode) == 1 ? 0 : 1); break;   // band-pass -> 2-pole
            case kEnvAmt: case kEnvInvert: case kFAttack: case kFDecay: case kFSustain: case kFRelease: applyFenv(); applyPm(); break;
            case kFilterVel: setKey("fenv_vel", ci(get(kFilterVel) * 1.27f, 0, 127)); break;
            case kVelSens: setKey("vca_vel", ci(get(kVelSens) * 1.27f, 0, 127)); break;
            case kAAttack: case kADecay: case kASustain: case kARelease: applyAenv(); break;
            case kLfoShape: case kLfoRate: case kLfoAmount: case kWmFreqA: case kWmFreqB: case kWmPwA: case kWmPwB: case kWmFilter: applyLfo(); break;
            case kWheelAmount: setKey("wheel_dest", 23); setKey("wheel_amt", ci(127.0f + get(kWheelAmount) * 0.01f * 127.0f * 0.4f, 0, 254)); break;
            case kPmEnv: case kPmFreqA: case kPmPwA: case kPmFilter: applyPm(); break;
            default: break;
        }
    }
};

MPC_PLUGIN_ENTRY(Druid)
