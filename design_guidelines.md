# Design Guidelines: Flask Image Preprocessing Application

## Design Approach

**Selected System:** Material Design 3 (adapted for web)
**Rationale:** This is a utility-focused, tool-heavy application requiring clear visual hierarchy, extensive controls, and data visualization. Material Design's emphasis on responsive grids, elevation for component hierarchy, and established interaction patterns makes it ideal for this preprocessing workflow.

## Typography System

**Primary Font:** Inter (via Google Fonts CDN)
**Secondary Font:** JetBrains Mono (for technical values/parameters)

**Hierarchy:**
- Page Titles: 32px, font-weight 600, tracking tight
- Section Headers: 24px, font-weight 600
- Tool Panel Labels: 14px, font-weight 500, uppercase, tracking wide
- Parameter Labels: 14px, font-weight 400
- Button Text: 14px, font-weight 500
- Technical Values (slider outputs, coordinates): 12px, JetBrains Mono, font-weight 400
- Help Text/Descriptions: 13px, font-weight 400, opacity 70%

## Layout & Spacing System

**Tailwind Units:** Use 2, 4, 6, 8, 12, 16 as primary spacing values
- Component padding: p-4, p-6
- Section margins: my-8, my-12
- Grid gaps: gap-4, gap-6
- Control spacing: space-y-4

**Grid Structure:**
- Gallery: grid-cols-2 md:grid-cols-3 lg:grid-cols-4
- Viewer Layout: Two-column split (60/40) for image display + controls panel
- Maximum container width: max-w-7xl

## Component Library

### Navigation Header
- Fixed top position with shadow elevation
- Height: h-16
- Logo/title left-aligned
- Upload button right-aligned, prominent styling
- Breadcrumb navigation for viewer page

### Gallery Page
- Card-based grid layout with hover elevation
- Image cards: aspect-square, overflow-hidden, rounded-lg
- Thumbnail with filename overlay on hover
- Delete icon (top-right corner with backdrop blur)
- Click to open in viewer

### Viewer/Editor Interface

**Split Layout:**
- Left Panel (60%): Image display area with split-view comparison
- Right Panel (40%): Scrollable controls sidebar with sticky header

**Image Display Area:**
- Container: min-h-screen, flex items-center justify-center
- Split-view comparison using two absolutely positioned images with clip-path
- Draggable vertical divider (w-1 handle, cursor-ew-resize)
- Zoom controls (bottom-right floating buttons)

**Controls Sidebar:**
- Sticky header with Undo/Redo/Reset/Download buttons (horizontal row, gap-2)
- Accordion sections for operation categories:
  - Basic Operations
  - Transforms
  - Advanced Processing
  - Channel Analysis

**Control Elements:**
- Sliders: Full-width with value display, labeled top and bottom (min/max)
- Buttons: Rectangular with rounded corners (rounded-md), consistent height h-10
- Select dropdowns: Full-width, h-10, same border style as inputs
- Number inputs: w-20, centered text, spinners visible

### Processing Controls Design

**Slider Component Pattern:**
- Label above (font-weight 500)
- Slider input (w-full, custom thumb styling)
- Current value display right-aligned (JetBrains Mono)
- Range indicators (min/max) below in smaller text

**Button Groups:**
- Rotation: Grid of 4 buttons (90° CW, 90° CCW, Flip H, Flip V)
- Edge Detection: Horizontal button group (Canny, Sobel, Prewitt)
- Threshold Type: Radio button group styled as segmented control

**Accordion Sections:**
- Headers: h-12, flex items-center justify-between, cursor-pointer
- Icons: Chevron down/up for expand state
- Content: p-4, space-y-4 for controls
- Dividers between sections

### Histogram Visualization
- Fixed height: h-48
- Canvas element for drawing
- Channel toggles (R, G, B, All) as chip buttons above chart
- Background with subtle grid lines

### Split-View Comparison Slider
- Full-height divider line (h-full, w-px)
- Circular drag handle (w-8 h-8, rounded-full, center-positioned)
- Handle with shadow and border for visibility
- Original image label (left, top-4)
- Processed image label (right, top-4)

### Action Buttons
- Primary (Download): Solid fill, h-10, px-6, rounded-md
- Secondary (Undo/Redo): Outlined, h-10, px-4
- Destructive (Reset, Delete): Outlined with warning treatment
- Icon buttons: w-10 h-10, rounded-md, icon centered

### Upload Interface (Index Page)
- Centered dropzone: border-2 border-dashed, rounded-lg, p-12
- Drag-over state: background opacity change
- File input hidden, triggered by dropzone click
- Upload icon (large, centered above text)
- Supported formats text below

### Error/Success Messages
- Toast notifications: Fixed bottom-right, rounded-lg, p-4, shadow-lg
- Auto-dismiss after 5 seconds
- Icons left-aligned, message right
- Slide-in animation from right

## Interaction Patterns

**Hover States:**
- Gallery cards: Slight elevation increase, scale-105 transform
- Buttons: Subtle background opacity shift
- Slider handles: Scale-110 transform

**Active States:**
- Buttons: Slight scale-down (scale-95)
- Accordion headers: Background treatment on click

**Loading States:**
- Processing operations: Overlay with spinner on image display
- Progress indicator for operations taking >500ms
- Skeleton loaders for gallery thumbnails

## Responsive Behavior

**Desktop (lg:):** Full two-column layout as described
**Tablet (md:):** Controls panel below image (stacked), full-width
**Mobile (base):** Single column, sticky controls at bottom, collapsible toolbar

## Images

**Hero Section:** None - this is a utility application, jump straight to upload interface
**Gallery Thumbnails:** User-uploaded images displayed as square crops
**Empty States:** Simple icon + text, no decorative imagery needed

This design prioritizes functional clarity, efficient workflow, and professional tooling aesthetic over decorative elements.