from combat.prng import DeterministicPRNG


class TestDeterministicPRNG:
    def test_same_seed_same_sequence(self):
        rng1 = DeterministicPRNG(42)
        rng2 = DeterministicPRNG(42)

        for _ in range(100):
            assert rng1.random() == rng2.random()

    def test_different_seeds_different_sequences(self):
        rng1 = DeterministicPRNG(42)
        rng2 = DeterministicPRNG(99)

        different = False
        for _ in range(10):
            if rng1.random() != rng2.random():
                different = True
                break
        assert different

    def test_uniform_range(self):
        rng = DeterministicPRNG(123)
        for _ in range(1000):
            val = rng.uniform(0.0, 1.0)
            assert 0.0 <= val <= 1.0
