# Quick Reference Card

## 🎨 Glassmorphism Classes

### Main Cards
```css
.glass-card              /* Login card */
.glass-card-signup       /* Signup card */
.glass-card-video        /* Video container */
```

### Components
```css
.glass-inner             /* Login inner container */
.glass-inner-signup      /* Signup inner container */
.glass-feature-card      /* Feature cards */
.glass-icon              /* Icon containers */
.glass-badge             /* Community badge */
```

## 🎬 Animation Classes

### Background
```css
.floating-hand           /* Login floating hands */
.sign-hand               /* Signup sign language hands */
.animated-circle         /* Login gradient circles */
.gradient-orb            /* Signup gradient orbs */
```

### Text & Icons
```css
.animate-wave            /* Waving hand */
.animate-text-shimmer    /* Multi-color shimmer */
.animate-scale-pulse     /* Size pulsing */
.animate-rotate-slow     /* Slow rotation */
.animate-rotate-y        /* 3D Y-axis rotation */
```

### Interactive
```css
.animate-bounce-gentle   /* Gentle bouncing */
.animate-pulse-slow      /* Slow opacity pulse */
.animate-wiggle          /* Side-to-side wiggle */
.animate-heartbeat       /* Heartbeat effect */
.animate-spin-slow       /* Slow spinning */
.animate-glow-border     /* Pulsing glow */
```

### Entrance
```css
.animate-fade-in         /* Fade in with slide */
.animate-fade-in-down    /* Fade from top */
.animate-fade-in-up      /* Fade from bottom */
.animate-slide-up        /* Slide up */
```

### Hover
```css
.hover-lift              /* Lift on hover */
.hover-lift-gentle       /* Gentle lift */
```

## 🎯 Key CSS Properties

### Glassmorphism
```css
background: rgba(255, 255, 255, 0.25);
backdrop-filter: blur(25px) saturate(180%);
border: 1px solid rgba(255, 255, 255, 0.4);
box-shadow: [multi-layer];
```

### Animations
```css
animation: [name] [duration] [timing] [iteration];
transform: translateY() rotate() scale();
transition: all 0.3s ease;
```

## 📱 Responsive Breakpoints

```css
/* Mobile */
@media (max-width: 767px) { }

/* Tablet */
@media (max-width: 1023px) { }

/* Desktop */
@media (min-width: 1024px) { }
```

## ♿ Accessibility

```css
/* Reduced Motion */
@media (prefers-reduced-motion: reduce) {
    /* Disable animations */
}
```

## 🌐 Browser Prefixes

```css
backdrop-filter: blur(20px);
-webkit-backdrop-filter: blur(20px);
```

## 🎨 Color Variables

```css
/* Primary */
#0ea5e9  /* Blue */
#d946ef  /* Purple */
#22c55e  /* Green */

/* Glass */
rgba(255, 255, 255, 0.25)  /* Background */
rgba(255, 255, 255, 0.4)   /* Border */
```

## 📏 Common Values

### Blur
- Heavy: 25px
- Medium: 15-20px
- Light: 10px

### Opacity
- Light: 0.15-0.25
- Medium: 0.3-0.4
- Heavy: 0.5-0.6

### Duration
- Fast: 0.3s
- Medium: 1-3s
- Slow: 15-25s

## 🔗 URLs

- Login: `/accounts/login/`
- Signup: `/accounts/signup/`
- Server: `http://127.0.0.1:8000/`

## 📚 Documentation

- ANIMATION_FEATURES.md
- GLASSMORPHISM_GUIDE.md
- BEFORE_AFTER_COMPARISON.md
- IMPLEMENTATION_SUMMARY.md
