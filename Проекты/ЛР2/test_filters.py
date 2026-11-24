import unittest

import numpy as np

import filters

class FilterTests(unittest.TestCase):
    def test_filters_keep_shape_and_rgb_type(self):
        image = np.full((7, 9, 3), 120, dtype=np.uint8)
        for result in (filters.emboss(image), filters.sharpen(image)):
            self.assertEqual(result.shape, image.shape)
            self.assertEqual(result.dtype, np.uint8)

    def test_constant_image_stays_constant(self):
        image = np.full((5, 6, 3), 80, dtype=np.uint8)
        np.testing.assert_array_equal(filters.emboss(image), image)
        np.testing.assert_array_equal(filters.sharpen(image), image)

    def test_filter_returns_new_array(self):
        image = np.arange(5 * 5 * 3, dtype=np.uint8).reshape((5, 5, 3))
        result = filters.sharpen(image)
        self.assertIsNot(result, image)
        self.assertEqual(result.shape, image.shape)

if __name__ == '__main__':
    unittest.main()
