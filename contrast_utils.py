#!/usr/bin/env python3
"""
Contrast Utilities for TableTopper
Ensures WCAG AA compliance (4.5:1 contrast ratio) for text readability.
"""

import re
from typing import Tuple, Optional


def parse_color(color_str: str) -> Optional[Tuple[int, int, int, float]]:
    """
    Parse color string to RGBA tuple (r, g, b, alpha).
    
    Supports:
    - #rgb, #rrggbb, #rrggbbaa
    - rgb(r, g, b), rgba(r, g, b, a)
    
    Args:
        color_str: Color string in various formats
        
    Returns:
        Tuple of (r, g, b, alpha) where r,g,b are 0-255 and alpha is 0.0-1.0,
        or None if parsing fails
    """
    if not color_str or not isinstance(color_str, str):
        return None
    
    color_str = color_str.strip()
    
    # Handle hex colors
    if color_str.startswith('#'):
        hex_color = color_str[1:]
        
        try:
            # #rgb format
            if len(hex_color) == 3:
                r = int(hex_color[0] * 2, 16)
                g = int(hex_color[1] * 2, 16)
                b = int(hex_color[2] * 2, 16)
                return (r, g, b, 1.0)
            
            # #rrggbb format
            elif len(hex_color) == 6:
                r = int(hex_color[0:2], 16)
                g = int(hex_color[2:4], 16)
                b = int(hex_color[4:6], 16)
                return (r, g, b, 1.0)
            
            # #rrggbbaa format
            elif len(hex_color) == 8:
                r = int(hex_color[0:2], 16)
                g = int(hex_color[2:4], 16)
                b = int(hex_color[4:6], 16)
                a = int(hex_color[6:8], 16) / 255.0
                return (r, g, b, a)
        except ValueError:
            return None
    
    # Handle rgb() and rgba() formats
    rgb_match = re.match(r'rgba?\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*(?:,\s*([\d.]+))?\s*\)', color_str)
    if rgb_match:
        r = int(rgb_match.group(1))
        g = int(rgb_match.group(2))
        b = int(rgb_match.group(3))
        a = float(rgb_match.group(4)) if rgb_match.group(4) else 1.0
        
        # Clamp values
        r = max(0, min(255, r))
        g = max(0, min(255, g))
        b = max(0, min(255, b))
        a = max(0.0, min(1.0, a))
        
        return (r, g, b, a)
    
    return None


def relative_luminance(r: int, g: int, b: int) -> float:
    """
    Calculate relative luminance according to WCAG 2.1.
    
    Args:
        r, g, b: RGB values (0-255)
        
    Returns:
        Relative luminance (0.0-1.0)
    """
    # Convert to 0-1 range
    r_srgb = r / 255.0
    g_srgb = g / 255.0
    b_srgb = b / 255.0
    
    # Apply gamma correction
    def gamma_correct(channel):
        if channel <= 0.03928:
            return channel / 12.92
        else:
            return ((channel + 0.055) / 1.055) ** 2.4
    
    r_linear = gamma_correct(r_srgb)
    g_linear = gamma_correct(g_srgb)
    b_linear = gamma_correct(b_srgb)
    
    # Calculate luminance
    return 0.2126 * r_linear + 0.7152 * g_linear + 0.0722 * b_linear


def contrast_ratio(fg_color: Tuple[int, int, int, float], 
                   bg_color: Tuple[int, int, int, float]) -> float:
    """
    Calculate contrast ratio between two colors according to WCAG 2.1.
    
    Args:
        fg_color: Foreground color as (r, g, b, alpha)
        bg_color: Background color as (r, g, b, alpha)
        
    Returns:
        Contrast ratio (1.0-21.0)
    """
    # Get RGB values (ignore alpha for luminance calculation)
    fg_lum = relative_luminance(fg_color[0], fg_color[1], fg_color[2])
    bg_lum = relative_luminance(bg_color[0], bg_color[1], bg_color[2])
    
    # Calculate contrast ratio
    lighter = max(fg_lum, bg_lum)
    darker = min(fg_lum, bg_lum)
    
    return (lighter + 0.05) / (darker + 0.05)


def is_transparent(color: Tuple[int, int, int, float], threshold: float = 0.3) -> bool:
    """
    Check if a color is effectively transparent.
    
    Args:
        color: Color as (r, g, b, alpha)
        threshold: Alpha threshold below which color is considered transparent
        
    Returns:
        True if color is transparent
    """
    return color[3] < threshold


def rgb_to_hsl(r: int, g: int, b: int) -> Tuple[float, float, float]:
    """
    Convert RGB to HSL color space.
    
    Args:
        r, g, b: RGB values (0-255)
        
    Returns:
        Tuple of (h, s, l) where h is 0-360, s and l are 0-1
    """
    r_norm = r / 255.0
    g_norm = g / 255.0
    b_norm = b / 255.0
    
    max_val = max(r_norm, g_norm, b_norm)
    min_val = min(r_norm, g_norm, b_norm)
    diff = max_val - min_val
    
    # Lightness
    l = (max_val + min_val) / 2.0
    
    # Saturation
    if diff == 0:
        h = 0
        s = 0
    else:
        s = diff / (2.0 - max_val - min_val) if l > 0.5 else diff / (max_val + min_val)
        
        # Hue
        if max_val == r_norm:
            h = 60 * (((g_norm - b_norm) / diff) % 6)
        elif max_val == g_norm:
            h = 60 * (((b_norm - r_norm) / diff) + 2)
        else:
            h = 60 * (((r_norm - g_norm) / diff) + 4)
    
    return (h, s, l)


def hsl_to_rgb(h: float, s: float, l: float) -> Tuple[int, int, int]:
    """
    Convert HSL to RGB color space.
    
    Args:
        h: Hue (0-360)
        s: Saturation (0-1)
        l: Lightness (0-1)
        
    Returns:
        Tuple of (r, g, b) where values are 0-255
    """
    c = (1 - abs(2 * l - 1)) * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = l - c / 2
    
    if h < 60:
        r_norm, g_norm, b_norm = c, x, 0
    elif h < 120:
        r_norm, g_norm, b_norm = x, c, 0
    elif h < 180:
        r_norm, g_norm, b_norm = 0, c, x
    elif h < 240:
        r_norm, g_norm, b_norm = 0, x, c
    elif h < 300:
        r_norm, g_norm, b_norm = x, 0, c
    else:
        r_norm, g_norm, b_norm = c, 0, x
    
    r = int((r_norm + m) * 255)
    g = int((g_norm + m) * 255)
    b = int((b_norm + m) * 255)
    
    return (r, g, b)


def adjust_lightness_for_contrast(fg_color: Tuple[int, int, int, float],
                                   bg_color: Tuple[int, int, int, float],
                                   min_ratio: float = 4.5) -> Optional[str]:
    """
    Adjust foreground color lightness while preserving hue and saturation.
    
    Args:
        fg_color: Foreground color as (r, g, b, alpha)
        bg_color: Background color as (r, g, b, alpha)
        min_ratio: Minimum contrast ratio
        
    Returns:
        Adjusted color string in hex format, or None if impossible
    """
    h, s, l = rgb_to_hsl(fg_color[0], fg_color[1], fg_color[2])
    bg_lum = relative_luminance(bg_color[0], bg_color[1], bg_color[2])
    
    # For low saturation (near gray), we can't preserve hue meaningfully
    if s < 0.1:
        return None
    
    # Try lightening and darkening with full saturation preserved
    best_color = None
    best_ratio = 0
    best_lightness_diff = float('inf')
    
    # Try a range of lightness values
    for new_l in [i / 40.0 for i in range(41)]:  # 0.0, 0.025, 0.05, ..., 1.0
        r, g, b = hsl_to_rgb(h, s, new_l)
        test_color = (r, g, b, 1.0)
        ratio = contrast_ratio(test_color, bg_color)
        
        if ratio >= min_ratio:
            lightness_diff = abs(new_l - l)
            # Prefer solutions closer to original lightness
            if ratio > best_ratio or (ratio >= min_ratio and lightness_diff < best_lightness_diff):
                best_ratio = ratio
                best_color = f'#{r:02x}{g:02x}{b:02x}'
                best_lightness_diff = lightness_diff
    
    # If we found a solution, return it
    if best_color:
        return best_color
    
    # If full saturation didn't work, try reducing saturation gradually
    for reduced_s in [s * 0.8, s * 0.6, s * 0.4, s * 0.2]:
        if reduced_s < 0.1:
            break
            
        for new_l in [i / 40.0 for i in range(41)]:
            r, g, b = hsl_to_rgb(h, reduced_s, new_l)
            test_color = (r, g, b, 1.0)
            ratio = contrast_ratio(test_color, bg_color)
            
            if ratio >= min_ratio:
                lightness_diff = abs(new_l - l)
                if ratio > best_ratio or (ratio >= min_ratio and lightness_diff < best_lightness_diff):
                    best_ratio = ratio
                    best_color = f'#{r:02x}{g:02x}{b:02x}'
                    best_lightness_diff = lightness_diff
    
    return best_color


def generate_scrim(bg_color: Tuple[int, int, int, float],
                   prefer_dark: bool = True,
                   alpha: float = 0.5) -> str:
    """
    Generate a semi-transparent scrim to improve text contrast.
    
    Args:
        bg_color: Background color to contrast against
        prefer_dark: Whether to prefer dark scrim (for light backgrounds)
        alpha: Alpha value for the scrim (0.0-1.0)
        
    Returns:
        RGBA color string for the scrim
    """
    bg_lum = relative_luminance(bg_color[0], bg_color[1], bg_color[2])
    
    # If background is light, use dark scrim; if dark, use light scrim
    if bg_lum > 0.5:
        return f'rgba(0, 0, 0, {alpha})'
    else:
        return f'rgba(255, 255, 255, {alpha})'


def ensure_contrast(fg_color_str: str, 
                   bg_color_str: str, 
                   min_ratio: float = 4.5,
                   fallback_bg: Optional[str] = None,
                   preserve_hue: bool = True) -> Tuple[str, Optional[str]]:
    """
    Ensure foreground color meets minimum contrast ratio against background.
    
    BRAND-PRESERVING STRATEGY (in order of preference):
    1. If background is transparent, suggest a scrim
    2. Try adjusting the foreground color's lightness while preserving hue
    3. Only as last resort, use black or white
    
    Args:
        fg_color_str: Foreground color string
        bg_color_str: Background color string
        min_ratio: Minimum contrast ratio (default 4.5 for WCAG AA)
        fallback_bg: Optional fallback background color for transparent backgrounds
        preserve_hue: Whether to try preserving hue (default True)
        
    Returns:
        Tuple of (adjusted_fg_color, suggested_scrim)
        - adjusted_fg_color: The foreground color (adjusted if needed)
        - suggested_scrim: Optional scrim color to place behind text (None if not needed)
    """
    fg_color = parse_color(fg_color_str)
    bg_color = parse_color(bg_color_str)
    
    # If parsing fails, return original
    if not fg_color:
        return (fg_color_str, None)
    
    # If background is transparent and no fallback, suggest a scrim
    if not bg_color or is_transparent(bg_color):
        if fallback_bg:
            bg_color = parse_color(fallback_bg)
            if not bg_color or is_transparent(bg_color):
                # Suggest a neutral dark scrim
                return (fg_color_str, 'rgba(0, 0, 0, 0.6)')
        else:
            # Suggest a scrim based on foreground color
            fg_lum = relative_luminance(fg_color[0], fg_color[1], fg_color[2])
            if fg_lum > 0.5:
                # Light text needs dark background
                return (fg_color_str, 'rgba(0, 0, 0, 0.6)')
            else:
                # Dark text needs light background
                return (fg_color_str, 'rgba(255, 255, 255, 0.6)')
    
    # Calculate current contrast
    current_ratio = contrast_ratio(fg_color, bg_color)
    
    # If contrast is sufficient, return original
    if current_ratio >= min_ratio:
        return (fg_color_str, None)
    
    # Strategy 1: Try adjusting lightness while preserving hue
    if preserve_hue:
        adjusted = adjust_lightness_for_contrast(fg_color, bg_color, min_ratio)
        if adjusted:
            return (adjusted, None)
    
    # Strategy 2: Try with a scrim
    scrim = generate_scrim(bg_color, alpha=0.6)
    scrim_color = parse_color(scrim)
    if scrim_color:
        # Test if original foreground works with scrim
        scrim_ratio = contrast_ratio(fg_color, scrim_color)
        if scrim_ratio >= min_ratio:
            return (fg_color_str, scrim)
        
        # Try adjusting foreground with scrim
        if preserve_hue:
            adjusted = adjust_lightness_for_contrast(fg_color, scrim_color, min_ratio)
            if adjusted:
                return (adjusted, scrim)
    
    # Strategy 3: Last resort - use black or white
    # But check if the color is already near-grayscale
    h, s, l = rgb_to_hsl(fg_color[0], fg_color[1], fg_color[2])
    is_grayscale = s < 0.1  # Low saturation = near gray
    
    black = (0, 0, 0, 1.0)
    white = (255, 255, 255, 1.0)
    
    black_ratio = contrast_ratio(black, bg_color)
    white_ratio = contrast_ratio(white, bg_color)
    
    # If both meet the minimum, pick the one closer to original lightness
    if black_ratio >= min_ratio and white_ratio >= min_ratio:
        if l < 0.5:
            return ('#000000', None)
        else:
            return ('#ffffff', None)
    
    # Pick whichever has better contrast
    if white_ratio > black_ratio:
        return ('#ffffff', None)
    else:
        return ('#000000', None)


def adjust_color_brightness(color_str: str, factor: float) -> str:
    """
    Adjust the brightness of a color by a factor.
    
    Args:
        color_str: Color string to adjust
        factor: Brightness factor (< 1.0 darkens, > 1.0 lightens)
        
    Returns:
        Adjusted color string in hex format
    """
    color = parse_color(color_str)
    if not color:
        return color_str
    
    r, g, b, a = color
    
    # Adjust RGB values
    r = max(0, min(255, int(r * factor)))
    g = max(0, min(255, int(g * factor)))
    b = max(0, min(255, int(b * factor)))
    
    # Return as hex
    return f'#{r:02x}{g:02x}{b:02x}'


def ensure_contrast_simple(fg_color_str: str,
                          bg_color_str: str,
                          min_ratio: float = 4.5,
                          fallback_bg: Optional[str] = None) -> str:
    """
    Simplified version that returns only the adjusted foreground color.
    
    This is a convenience wrapper around ensure_contrast() that only returns
    the adjusted foreground color, ignoring scrim suggestions.
    
    Args:
        fg_color_str: Foreground color string
        bg_color_str: Background color string  
        min_ratio: Minimum contrast ratio (default 4.5 for WCAG AA)
        fallback_bg: Optional fallback background color for transparent backgrounds
        
    Returns:
        Adjusted foreground color string
    """
    adjusted_fg, _ = ensure_contrast(fg_color_str, bg_color_str, min_ratio, fallback_bg)
    return adjusted_fg
