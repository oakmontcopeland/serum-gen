from generator import SerumGenEngine, FXPWriter


def test_generate_and_serialize():
    engine = SerumGenEngine("Melodic Techno")
    dna = engine.generate()
    assert dna.patch_type in {"Lead", "Pluck", "Pad", "Bass"}
    fxp = FXPWriter.create_fxp(dna)
    assert fxp[:4] == b"CcnK"
    assert len(fxp) > 64
