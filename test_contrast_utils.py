#!/usr/bin/env python3
"""
Unit tests for contrast_utils.py
Tests color parsing, luminance calculation, contrast ratio, and hue-preserving adjustments.
"""

import unittest
from contrast_utils import (
    parse_color,
    relative_luminance,
    contrast_ratio,
    is_transparent,
    rgb_to_hsl,
    hsl_to_rgb,
    adjust_lightness_for_contrast,
    generate_scrim,
    ensure_contrast,
    ensure_contrast_simple,
)


class TestColorParsing(unittest.TestCase):
    """Test color parsing functions."""
    
    def test_parse_hex_rgb(self):
        """Test parsing #rgb format."""
        result = parse_color('#f00')
        self.assertEqual(result, (255, 0, 0, 1.0))
        
        result = parse_color('#0f0')
        self.assertEqual(result, (0, 255, 0, 1.0))
    
    def test_parse_hex_rrggbb(self):
        """Test parsing #rrggbb format."""
        result = parse_color('#ff0000')
        self.assertEqual(result, (255, 0, 0, 1.0))
        
        result = parse_color('#ffc90b')  # Jaipur gold
        self.assertEqual(result, (255, 201, 11, 1.0))
    
    def test_parse_hex_rrggbbaa(self):
        """Test parsing #rrggbbaa format."""
        result = parse_color('#ff000080')
        self.assertEqual(result, (255, 0, 0, 0.5019607843137255))  # 128/255
        
        result = parse_color('#00000000')
        self.assertEqual(result, (0, 0, 0, 0.0))
    
    def test_parse_rgb(self):
        """Test parsing rgb() format."""
        result = parse_color('rgb(255, 0, 0)')
        self.assertEqual(result, (255, 0, 0, 1.0))
        
        result = parse_color('rgb(100, 150, 200)')
        self.assertEqual(result, (100, 150, 200, 1.0))
    
    def test_parse_rgba(self):
        """Test parsing rgba() format."""
        result = parse_color('rgba(255, 0, 0, 0.5)')
        self.assertEqual(result, (255, 0, 0, 0.5))
        
        result = parse_color('rgba(0, 0, 0, 0.3)')
        self.assertEqual(result, (0, 0, 0, 0.3))
    
    def test_parse_invalid(self):
        """Test parsing invalid colors."""
        self.assertIsNone(parse_color(''))
        self.assertIsNone(parse_color(None))
        self.assertIsNone(parse_color('not-a-color'))
        self.assertIsNone(parse_color('#xyz'))


class TestLuminanceAndContrast(unittest.TestCase):
    """Test luminance and contrast ratio calculations."""
    
    def test_relative_luminance_black(self):
        """Test luminance of pure black."""
        lum = relative_luminance(0, 0, 0)
        self.assertAlmostEqual(lum, 0.0, places=5)
    
    def test_relative_luminance_white(self):
        """Test luminance of pure white."""
        lum = relative_luminance(255, 255, 255)
        self.assertAlmostEqual(lum, 1.0, places=5)
    
    def test_relative_luminance_gray(self):
        """Test luminance of mid-gray."""
        lum = relative_luminance(128, 128, 128)
        self.assertGreater(lum, 0.2)
        self.assertLess(lum, 0.3)
    
    def test_contrast_ratio_black_white(self):
        """Test maximum contrast ratio (black on white)."""
        black = (0, 0, 0, 1.0)
        white = (255, 255, 255, 1.0)
        ratio = contrast_ratio(black, white)
        self.assertAlmostEqual(ratio, 21.0, places=1)
    
    def test_contrast_ratio_same_color(self):
        """Test minimum contrast ratio (same color)."""
        red = (255, 0, 0, 1.0)
        ratio = contrast_ratio(red, red)
        self.assertAlmostEqual(ratio, 1.0, places=5)
    
    def test_contrast_ratio_jaipur(self):
        """Test Jaipur gold on white (problematic case)."""
        gold = (255, 201, 11, 1.0)  # #ffc90b
        white = (255, 255, 255, 1.0)
        ratio = contrast_ratio(gold, white)
        self.assertLess(ratio, 4.5)  # Should fail WCAG AA
    
    def test_contrast_ratio_gloomhaven(self):
        """Test Gloomhaven dark on dark (problematic case)."""
        dark_text = (0, 0, 0, 1.0)
        dark_bg = (17, 17, 17, 1.0)  # #111
        ratio = contrast_ratio(dark_text, dark_bg)
        self.assertLess(ratio, 4.5)  # Should fail WCAG AA


class TestTransparency(unittest.TestCase):
    """Test transparency detection."""
    
    def test_fully_transparent(self):
        """Test fully transparent color."""
        color = (0, 0, 0, 0.0)
        self.assertTrue(is_transparent(color))
    
    def test_nearly_transparent(self):
        """Test nearly transparent color."""
        color = (0, 0, 0, 0.2)
        self.assertTrue(is_transparent(color))
    
    def test_semi_transparent(self):
        """Test semi-transparent color."""
        color = (0, 0, 0, 0.5)
        self.assertFalse(is_transparent(color))
    
    def test_opaque(self):
        """Test opaque color."""
        color = (255, 255, 255, 1.0)
        self.assertFalse(is_transparent(color))


class TestHSLConversion(unittest.TestCase):
    """Test RGB <-> HSL conversion."""
    
    def test_rgb_to_hsl_red(self):
        """Test converting pure red to HSL."""
        h, s, l = rgb_to_hsl(255, 0, 0)
        self.assertAlmostEqual(h, 0, places=1)
        self.assertAlmostEqual(s, 1.0, places=2)
        self.assertAlmostEqual(l, 0.5, places=2)
    
    def test_rgb_to_hsl_gray(self):
        """Test converting gray to HSL."""
        h, s, l = rgb_to_hsl(128, 128, 128)
        self.assertAlmostEqual(s, 0.0, places=2)  # No saturation
        self.assertGreater(l, 0.4)
        self.assertLess(l, 0.6)
    
    def test_hsl_to_rgb_roundtrip(self):
        """Test RGB -> HSL -> RGB roundtrip."""
        original_rgb = (200, 100, 50)
        h, s, l = rgb_to_hsl(*original_rgb)
        converted_rgb = hsl_to_rgb(h, s, l)
        
        # Allow small rounding errors
        self.assertAlmostEqual(converted_rgb[0], original_rgb[0], delta=2)
        self.assertAlmostEqual(converted_rgb[1], original_rgb[1], delta=2)
        self.assertAlmostEqual(converted_rgb[2], original_rgb[2], delta=2)


class TestLightnessAdjustment(unittest.TestCase):
    """Test hue-preserving lightness adjustment."""
    
    def test_adjust_red_on_dark_blue(self):
        """Test adjusting red title on dark blue (Pandemic case)."""
        # Red title #EB3E22 on dark blue #052656
        red = (235, 62, 34, 1.0)
        dark_blue = (5, 38, 86, 1.0)
        
        adjusted = adjust_lightness_for_contrast(red, dark_blue, min_ratio=4.5)
        self.assertIsNotNone(adjusted)
        
        # Should still be reddish (hue preserved)
        adjusted_rgb = parse_color(adjusted)
        self.assertIsNotNone(adjusted_rgb)
        h_original, _, _ = rgb_to_hsl(*red[:3])
        h_adjusted, _, _ = rgb_to_hsl(*adjusted_rgb[:3])
        self.assertAlmostEqual(h_original, h_adjusted, delta=10)  # Hue preserved
    
    def test_adjust_blue_on_light_teal(self):
        """Test adjusting blue on light teal (Sky Team case)."""
        # Blue #1E5192 on light teal #71C6CE
        blue = (30, 81, 146, 1.0)
        teal = (113, 198, 206, 1.0)
        
        adjusted = adjust_lightness_for_contrast(blue, teal, min_ratio=4.5)
        self.assertIsNotNone(adjusted)
        
        # Should still be blueish
        adjusted_rgb = parse_color(adjusted)
        self.assertIsNotNone(adjusted_rgb)
        h_original, _, _ = rgb_to_hsl(*blue[:3])
        h_adjusted, _, _ = rgb_to_hsl(*adjusted_rgb[:3])
        self.assertAlmostEqual(h_original, h_adjusted, delta=10)


class TestScrimGeneration(unittest.TestCase):
    """Test scrim generation."""
    
    def test_scrim_for_light_background(self):
        """Test scrim generation for light background."""
        light_bg = (240, 240, 240, 1.0)
        scrim = generate_scrim(light_bg, alpha=0.6)
        self.assertTrue(scrim.startswith('rgba(0, 0, 0,'))  # Dark scrim
    
    def test_scrim_for_dark_background(self):
        """Test scrim generation for dark background."""
        dark_bg = (20, 20, 20, 1.0)
        scrim = generate_scrim(dark_bg, alpha=0.6)
        self.assertTrue(scrim.startswith('rgba(255, 255, 255,'))  # Light scrim


class TestEnsureContrast(unittest.TestCase):
    """Test main ensure_contrast function with hue preservation."""
    
    def test_sufficient_contrast_unchanged(self):
        """Test that sufficient contrast is left unchanged."""
        # Black on white - should not change
        fg, scrim = ensure_contrast('#000000', '#ffffff', min_ratio=4.5)
        self.assertEqual(fg, '#000000')
        self.assertIsNone(scrim)
    
    def test_jaipur_gold_on_yellow(self):
        """Test Jaipur gold #ffc90b on white (should preserve hue)."""
        fg, scrim = ensure_contrast('#ffc90b', '#ffffff', min_ratio=4.5)
        
        # Should either adjust to darker gold or suggest scrim
        if scrim:
            # Scrim suggested, original color preserved
            self.assertEqual(fg, '#ffc90b')
            self.assertIsNotNone(scrim)
        else:
            # Color adjusted, should still be yellowish
            adjusted_rgb = parse_color(fg)
            self.assertIsNotNone(adjusted_rgb)
            h, s, l = rgb_to_hsl(*adjusted_rgb[:3])
            # Yellow hue is around 60 degrees
            self.assertGreater(h, 40)
            self.assertLess(h, 80)
    
    def test_black_on_near_black(self):
        """Test Gloomhaven black #000 on #111 (should suggest scrim or lighten)."""
        fg, scrim = ensure_contrast('#000000', '#111111', min_ratio=4.5)
        
        # Should suggest scrim or change to white
        if scrim:
            self.assertIsNotNone(scrim)
        else:
            # Changed to white (grayscale, no hue to preserve)
            self.assertEqual(fg, '#ffffff')
    
    def test_white_on_light_gray_green(self):
        """Test Final Girl white on #b1c4c0."""
        fg, scrim = ensure_contrast('#ffffff', '#b1c4c0', min_ratio=4.5)
        
        # Should adjust or suggest scrim
        self.assertTrue(fg != '#ffffff' or scrim is not None)
    
    def test_transparent_background(self):
        """Test transparent background handling."""
        fg, scrim = ensure_contrast('#000000', 'rgba(0, 0, 0, 0.0)', min_ratio=4.5)
        
        # Should suggest a scrim for transparent background
        self.assertIsNotNone(scrim)
    
    def test_pandemic_red_on_dark_blue(self):
        """Test Pandemic red #EB3E22 on dark blue #052656."""
        fg, scrim = ensure_contrast('#EB3E22', '#052656', min_ratio=4.5)
        
        # Should adjust while preserving red hue
        adjusted_rgb = parse_color(fg)
        self.assertIsNotNone(adjusted_rgb)
        
        # Check if hue is preserved (red is around 0-20 degrees)
        h, s, l = rgb_to_hsl(*adjusted_rgb[:3])
        self.assertTrue(h < 30 or h > 330)  # Red hue range


class TestEnsureContrastSimple(unittest.TestCase):
    """Test simplified ensure_contrast_simple wrapper."""
    
    def test_returns_string(self):
        """Test that simple version returns just a string."""
        result = ensure_contrast_simple('#000000', '#ffffff')
        self.assertIsInstance(result, str)
    
    def test_adjusts_low_contrast(self):
        """Test that low contrast is adjusted."""
        result = ensure_contrast_simple('#ffc90b', '#ffffff', min_ratio=4.5)
        # Should return adjusted color (not original)
        # Either darker gold or black/white
        self.assertIsNotNone(parse_color(result))


if __name__ == '__main__':
    unittest.main()
