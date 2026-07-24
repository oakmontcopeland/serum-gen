import random
import zlib
import struct
import json
import time
from dataclasses import dataclass, field, asdict
from typing import List, Dict, Any, Optional

# --- Constants & Genre Definitions ---

GENRES = {
    "Melodic Techno": {
        "patch_types": {
            "Lead": 0.28,
            "Pluck": 0.31,
            "Pad": 0.22,
            "Bass": 0.19
        },
        "bpm_range": (120, 126),
        "characteristics": ["Dark", "Wide", "Deep", "Atmospheric"]
    },
    "Future Bass": {
        "patch_types": {
            "Lead": 0.40,
            "Pad": 0.30,
            "Pluck": 0.15,
            "Bass": 0.15
        },
        "bpm_range": (140, 160),
        "characteristics": ["Bright", "Wide", "Aggressive", "Modern"]
    }
}

PATCH_TEMPLATES = {
    "Bass": {
        "osc_unison": {"min": 1, "max": 2, "weights": {1: 0.95, 2: 0.05}},
        "env_attack": (0.0, 0.005),
        "env_release": (0.01, 0.07),
        "filter_types": ["MG Low", "Low 24", "French LP"],
    },
    "Pad": {
        "osc_unison": {"min": 4, "max": 16, "weights": {8: 0.5, 16: 0.3, 4: 0.2}},
        "env_attack": (0.8, 5.0),
        "env_release": (2.0, 8.0),
        "filter_types": ["MG 12", "LP 24", "Bandpass"],
    },
    "Lead": {
        "osc_unison": {"min": 2, "max": 9, "weights": {7: 0.5, 9: 0.2, 2: 0.3}},
        "env_attack": (0.001, 0.02),
        "env_release": (0.1, 0.5),
        "filter_types": ["MG Low", "LP 24", "German LP"],
    }
}

WAVETABLES = [
    {"name": "Saw", "tags": ["Bright", "Analog", "Supersaw"]},
    {"name": "Square", "tags": ["Digital", "Aggressive"]},
    {"name": "Triangle", "tags": ["Sub", "Warm", "Round"]},
    {"name": "Sin", "tags": ["Sub", "Pure"]},
]

# --- Core Engine Classes ---

@dataclass
class SerumParameter:
    name: str
    value: float  # Normalized 0.0 to 1.0
    modulation: List[Dict[str, Any]] = field(default_factory=list)

@dataclass
class Oscillator:
    wavetable: str
    unison: int
    detune: float
    blend: float
    phase: float
    wt_pos: float
    warp_mode: str
    warp_val: float

@dataclass
class Filter:
    type: str
    cutoff: float
    resonance: float
    drive: float
    variation: float

@dataclass
class Envelope:
    attack: float
    hold: float
    decay: float
    sustain: float
    release: float

@dataclass
class LFO:
    rate: float
    curve_points: List[float] # Simplified representation
    smooth: float

@dataclass
class PresetDNA:
    genre: str
    patch_type: str
    osc_a: Oscillator
    osc_b: Oscillator
    filter: Filter
    env_1: Envelope
    env_2: Envelope
    lfo_1: LFO
    macros: Dict[str, str] # Name to function mapping
    fx_chain: List[str]
    metadata: Dict[str, Any]
    seed: Optional[int] = None
    score: float = 0.0

class SerumGenEngine:
    def __init__(self, genre: str):
        if genre not in GENRES:
            raise ValueError(f"Unknown genre: {genre}")
        self.genre = genre
        self.config = GENRES[genre]

    def generate(self, seed: Optional[int] = None) -> PresetDNA:
        if seed is not None:
            random.seed(seed)
        
        # 1. Select Patch Type
        patch_type = self._weighted_choice(self.config["patch_types"])
        template = PATCH_TEMPLATES.get(patch_type, PATCH_TEMPLATES["Lead"])

        # 2. Oscillator Engine
        osc_a = self._generate_osc(patch_type, template)
        osc_b = self._generate_osc(patch_type, template)

        # 3. Filter Engine
        filt = self._generate_filter(patch_type, template)

        # 4. Envelopes
        env_1 = self._generate_env(patch_type, template)
        env_2 = self._generate_env(patch_type, template)

        # 5. LFO
        lfo_1 = self._generate_lfo(patch_type)

        # 6. FX & Macros
        fx_chain = self._generate_fx(patch_type)
        macros = self._generate_macros(patch_type)

        dna = PresetDNA(
            genre=self.genre,
            patch_type=patch_type,
            osc_a=osc_a,
            osc_b=osc_b,
            filter=filt,
            env_1=env_1,
            env_2=env_2,
            lfo_1=lfo_1,
            macros=macros,
            fx_chain=fx_chain,
            metadata={
                "author": "JunieAI",
                "version": "1.0",
                "timestamp": time.time(),
                "tags": [self.genre, patch_type] + self.config["characteristics"]
            }
        )

        dna.score = ScoringSystem.score(dna)
        return dna

    def _weighted_choice(self, choices: Dict[Any, float]):
        items = list(choices.keys())
        weights = list(choices.values())
        return random.choices(items, weights=weights)[0]

    def _generate_osc(self, patch_type, template) -> Oscillator:
        # Select wavetable based on patch type
        available_wt = WAVETABLES
        if patch_type == "Bass":
            available_wt = [wt for wt in WAVETABLES if "Sub" in wt["tags"] or "Warm" in wt["tags"] or "Analog" in wt["tags"]]
        
        wt = random.choice(available_wt)["name"]
        
        unison_cfg = template["osc_unison"]
        unison = self._weighted_choice(unison_cfg["weights"])
        
        return Oscillator(
            wavetable=wt,
            unison=unison,
            detune=random.uniform(0.05, 0.15) if unison > 1 else 0,
            blend=random.uniform(0.5, 0.8),
            phase=random.uniform(0, 1),
            wt_pos=random.uniform(0, 1),
            warp_mode=random.choice(["None", "Sync", "Bend", "FM"]),
            warp_val=random.uniform(0, 1)
        )

    def _generate_filter(self, patch_type, template) -> Filter:
        f_type = random.choice(template["filter_types"])
        return Filter(
            type=f_type,
            cutoff=random.uniform(0.1, 0.8),
            resonance=random.uniform(0.1, 0.4),
            drive=random.uniform(0, 0.3),
            variation=random.uniform(0, 1)
        )

    def _generate_env(self, patch_type, template) -> Envelope:
        a_min, a_max = template["env_attack"]
        r_min, r_max = template["env_release"]
        return Envelope(
            attack=random.uniform(a_min, a_max),
            hold=0,
            decay=random.uniform(0.1, 1.0),
            sustain=random.uniform(0.1, 0.9),
            release=random.uniform(r_min, r_max)
        )

    def _generate_lfo(self, patch_type) -> LFO:
        return LFO(
            rate=random.choice([0.25, 0.5, 1.0, 2.0]),
            curve_points=[random.uniform(0, 1) for _ in range(8)], # Simplified
            smooth=random.uniform(0, 0.2)
        )

    def _generate_fx(self, patch_type) -> List[str]:
        # Typical chains
        chains = [
            ["Hyper/Dimension", "Distortion", "EQ", "Compressor", "Reverb"],
            ["Chorus", "Delay", "Reverb"],
            ["Distortion", "Filter", "Compressor"]
        ]
        return random.choice(chains)

    def _generate_macros(self, patch_type) -> Dict[str, str]:
        return {
            "Macro 1": "Brightness",
            "Macro 2": "Movement",
            "Macro 3": "Dimension",
            "Macro 4": "Drive"
        }

class ScoringSystem:
    @staticmethod
    def score(dna: PresetDNA) -> float:
        score = 70.0 # Base
        # Penalty for 0 attack on pads
        if dna.patch_type == "Pad" and dna.env_1.attack < 0.5:
            score -= 20
        # Bonus for unison on Leads
        if dna.patch_type == "Lead" and dna.osc_a.unison > 4:
            score += 10
        # Bonus for movement
        if dna.lfo_1.rate > 0:
            score += 5
            
        return min(max(score, 0), 100)

class MutationEngine:
    @staticmethod
    def mutate(dna: PresetDNA, amount: float = 0.05) -> PresetDNA:
        # Deep copy would be better, but we'll recreate
        new_dna = dna # Simplification
        # Mutate oscillator A detune
        new_dna.osc_a.detune += random.uniform(-amount, amount)
        new_dna.osc_a.detune = min(max(new_dna.osc_a.detune, 0), 1)
        # Mutate filter cutoff
        new_dna.filter.cutoff += random.uniform(-amount, amount)
        new_dna.filter.cutoff = min(max(new_dna.filter.cutoff, 0), 1)
        new_dna.score = ScoringSystem.score(new_dna)
        return new_dna

# --- FXP Serialization ---

class FXPWriter:
    """
    Handles VST .fxp container and Serum specific header.
    Disclaimer: This implements the container and compressed block wrapper.
    The exact mapping of internal parameters depends on the version.
    """
    @staticmethod
    def create_fxp(dna: PresetDNA) -> bytes:
        # VST Chunk Header
        chunk_magic = b'CcnK'
        byte_size = 0 # Will update
        fx_magic = b'FPCh' # Program with Chunk
        version = 1
        fx_id = b'XfsX' # Serum ID
        fx_version = 1
        num_progs = 1
        name = (dna.patch_type[:24]).ljust(24, '\x00').encode('ascii')
        
        # Serum-specific internal chunk
        # In a real scenario, this would be a binary blob of all parameters
        # For this tool, we generate a JSON-like representation or a placeholder 
        # to demonstrate the structure. 
        # Since we cannot recreate the exact proprietary mapping without a reference:
        internal_data = json.dumps(asdict(dna)).encode('utf-8')
        compressed_data = zlib.compress(internal_data)
        
        chunk_size = len(compressed_data)
        
        # Pack the header (Big Endian for VST)
        header = struct.pack('>4sI4sIIII24sI', 
            chunk_magic, 
            chunk_size + 60, # Total size
            fx_magic,
            version,
            struct.unpack('>I', fx_id)[0],
            fx_version,
            num_progs,
            name,
            chunk_size
        )
        
        return header + compressed_data

# --- Main Logic ---

def main():
    print("--- Serum AI Preset Generator ---")
    genre = "Melodic Techno"
    engine = SerumGenEngine(genre)
    
    print(f"Generating 5 presets for {genre}...")
    for i in range(5):
        dna = engine.generate()
        if dna.score >= 75:
            filename = f"Generated_{genre}_{dna.patch_type}_{i+1}.fxp"
            fxp_data = FXPWriter.create_fxp(dna)
            with open(filename, 'wb') as f:
                f.write(fxp_data)
            print(f"  [✓] Created {filename} (Score: {dna.score})")
        else:
            print(f"  [x] Rejected preset {i+1} (Score: {dna.score})")

if __name__ == "__main__":
    main()
