# ChatEngine Logo Component

## Overview
The ChatEngine logo is a custom SVG component that represents the application's identity through visual symbolism.

## Design Concept

### Visual Elements
1. **Chat Bubble**: Rounded rectangle with a speech tail, representing communication
2. **Glowing Engine Core**: Concentric circles in the center representing the AI processing power
3. **Color Scheme**: Teal to blue gradient (#14B8A6 to #0EA5E9) with soft transitions

### Symbolism
- **Chat Bubble**: Communication, conversation, dialogue
- **Glowing Core**: The "engine" at the heart of the chat - AI intelligence and processing
- **Pulse Animation**: Active, live processing - the engine is always working
- **Gradient Colors**: Modern, technological, trustworthy (teal/blue color psychology)

## Technical Details

### SVG Structure
```
Chat Bubble (gradient fill, rounded corners)
  └─> Glowing Engine Core (center)
      ├─> Outer glow ring (pulsing animation)
      ├─> Middle layer (gradient)
      ├─> Bright center (solid blue)
      ├─> White core (highlight)
      └─> Glass effect highlight
```

### Gradients Used
1. **bubbleGradient**: Linear gradient from teal (#14B8A6) to blue (#0EA5E9)
2. **coreGlow**: Radial gradient for the engine core glow effect

### Filters
- **glow**: Gaussian blur for the outer glow effect on the engine core

### Animations
- **ping-slow**: 3-second infinite pulse animation on the outer ring
- Creates a "breathing" effect showing active processing

## Usage

### Basic Usage
```tsx
import { ChatEngineLogo } from '../atoms/ChatEngineLogo';

<ChatEngineLogo size={32} />
```

### With Custom Size
```tsx
<ChatEngineLogo size={48} />
<ChatEngineLogo size={24} />
<ChatEngineLogo size={64} />
```

### With Custom Classes
```tsx
<ChatEngineLogo size={32} className="mr-2" />
<ChatEngineLogo size={48} className="hover:scale-110 transition-transform" />
```

## Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| size | number | 32 | Size of the logo in pixels (width and height) |
| className | string | '' | Additional CSS classes for styling |

## Color Palette

### Primary Colors
- **Teal Start**: `#14B8A6` - Vibrant, energetic
- **Blue End**: `#0EA5E9` - Professional, trustworthy

### Core Glow Colors
- **Light Blue**: `#60A5FA` - Bright, visible center
- **Medium Blue**: `#3B82F6` - Main glow color
- **Dark Blue**: `#2563EB` - Glow fade
- **Deepest Blue**: `#1D4ED8` - Outer glow edge

### Accent
- **White**: `#FFFFFF` - Highlight and glass effect

## Animation Details

### Pulse Effect
- **Duration**: 3 seconds
- **Timing**: cubic-bezier(0, 0, 0.2, 1)
- **Repeat**: Infinite
- **Effect**: Scale from 1 to 1.3 with opacity fade

The animation creates a subtle "breathing" effect that draws attention to the engine core without being distracting.

## Design Philosophy

1. **Simplicity**: Clean, recognizable shape
2. **Symbolism**: Every element has meaning
3. **Modern**: Gradients, glows, and animations
4. **Scalable**: SVG format works at any size
5. **Accessible**: High contrast, clear visual hierarchy

## Integration

The logo is currently used in:
- **Sidebar Header**: Next to "Chat Engine" title (32px)
- Can be used in:
  - Login/Register pages (larger size)
  - Favicon (16px, 32px)
  - Loading screens (64px+)
  - Documentation headers
  - Marketing materials

## Future Enhancements

Possible improvements:
1. **Dark mode variant**: Adjusted colors for dark backgrounds
2. **Monochrome version**: Single color for special contexts
3. **Icon-only version**: Just the engine core for small spaces
4. **Animated hover state**: Interactive glow intensity
5. **Accessibility improvements**: Add ARIA labels and title elements
