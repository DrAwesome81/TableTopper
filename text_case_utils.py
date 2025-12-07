#!/usr/bin/env python3
"""
Text case transformation utilities for TableTopper.
"""

def transform_text_case(text, case_type):
    """
    Transform text based on the specified case type.
    
    Args:
        text (str): The text to transform
        case_type (str): The case transformation to apply
        
    Returns:
        str: The transformed text
    """
    if not text or not case_type or case_type == 'normal':
        return text
    
    case_type = case_type.lower()
    
    if case_type == 'uppercase':
        return text.upper()
    elif case_type == 'lowercase':
        return text.lower()
    elif case_type == 'title':
        return text.title()
    elif case_type == 'capitalize':
        return text.capitalize()
    elif case_type == 'sentence':
        # Capitalize first letter of each sentence
        sentences = text.split('. ')
        return '. '.join(sentence.capitalize() for sentence in sentences)
    elif case_type == 'alternating':
        # Alternating case (like aLtErNaTiNg)
        result = []
        for i, char in enumerate(text):
            if char.isalpha():
                if i % 2 == 0:
                    result.append(char.lower())
                else:
                    result.append(char.upper())
            else:
                result.append(char)
        return ''.join(result)
    elif case_type == 'inverse':
        # Inverse case (swap upper/lower)
        result = []
        for char in text:
            if char.isupper():
                result.append(char.lower())
            elif char.islower():
                result.append(char.upper())
            else:
                result.append(char)
        return ''.join(result)
    else:
        # Unknown case type, return original text
        return text

def get_available_case_types():
    """
    Get a list of available case transformation types.
    
    Returns:
        list: List of available case types
    """
    return [
        'normal',      # No transformation
        'uppercase',   # ALL UPPERCASE
        'lowercase',   # all lowercase
        'title',       # Title Case
        'capitalize',  # Capitalize First Letter Only
        'sentence',    # Sentence case (capitalize first letter of each sentence)
        'alternating', # aLtErNaTiNg CaSe
        'inverse'      # iNVERSE cASE
    ]

def apply_case_to_widget_text(widget, case_type):
    """
    Apply case transformation to a widget's text.
    
    Args:
        widget: The widget to transform
        case_type (str): The case transformation to apply
    """
    if not widget or not hasattr(widget, 'text') or not hasattr(widget, 'setText'):
        return
    
    current_text = widget.text()
    if current_text:
        transformed_text = transform_text_case(current_text, case_type)
        widget.setText(transformed_text)

def apply_case_to_widget_placeholder(widget, case_type):
    """
    Apply case transformation to a widget's placeholder text.
    
    Args:
        widget: The widget to transform
        case_type (str): The case transformation to apply
    """
    if not widget or not hasattr(widget, 'placeholderText') or not hasattr(widget, 'setPlaceholderText'):
        return
    
    current_placeholder = widget.placeholderText()
    if current_placeholder:
        transformed_placeholder = transform_text_case(current_placeholder, case_type)
        widget.setPlaceholderText(transformed_placeholder)

