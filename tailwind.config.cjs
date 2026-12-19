/** @type {import('tailwindcss').Config} */
globalThis.tailwind = globalThis.tailwind || {};
globalThis.tailwind.config = {
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        'success': '#15803D',
        'on-success': '#FFFFFF',
        'success-container': '#DCFCE7',
        'on-success-container': '#14532D',
        'warning': '#B45309',
        'on-warning': '#FFFFFF',
        'warning-container': '#FEF3C7',
        'on-warning-container': '#78350F',
        'light-primary': '#2F5D8A',
        'light-on-primary': '#FFFFFF',
        'light-primary-container': '#E8F0F8',
        'light-on-primary-container': '#103252',
        'light-secondary': '#475569',
        'light-on-secondary': '#FFFFFF',
        'light-secondary-container': '#E2E8F0',
        'light-on-secondary-container': '#1E293B',
        'light-error': '#BA1A1A',
        'light-on-error': '#FFFFFF',
        'light-error-container': '#FEE2E2',
        'light-on-error-container': '#7F1D1D',
        'light-background': '#F4F6F9',
        'light-on-background': '#0F213A',
        'light-surface': '#F4F6F9',
        'light-surface-container-lowest': '#FFFFFF',
        'light-surface-container-low': '#F8FAFC',
        'light-surface-container': '#F1F5F9',
        'light-surface-container-high': '#E8EDF3',
        'light-on-surface': '#0F213A',
        'light-on-surface-variant': '#475569',
        'light-outline': '#94A3B8',
        'light-outline-variant': '#DCE2EA',
      },
      borderRadius: {
        'sm': '4px',
        'DEFAULT': '6px',
        'md': '6px',
        'lg': '8px',
        'full': '9999px',
      },
      spacing: {
        'gutter-xs': '4px',
        'gutter-sm': '8px',
        'gutter-md': '16px',
        'gutter-lg': '24px',
        'gutter-xl': '32px',
        'sidebar-width': '220px',
      },
      fontFamily: {
        'headline': ['"Inter"', 'sans-serif'],
        'title': ['"Inter"', 'sans-serif'],
        'body': ['"Inter"', 'sans-serif'],
        'label': ['"Inter"', 'sans-serif'],
        'mono': ['"Source Code Pro"', 'monospace'],
      },
      fontSize: {
        'headline-lg': ['24px', { lineHeight: '32px', letterSpacing: '-0.02em', fontWeight: '600' }],
        'headline-md': ['18px', { lineHeight: '26px', letterSpacing: '-0.01em', fontWeight: '600' }],
        'title-md': ['15px', { lineHeight: '22px', letterSpacing: '0em', fontWeight: '600' }],
        'body-md': ['14px', { lineHeight: '20px', letterSpacing: '0em', fontWeight: '400' }],
        'body-sm': ['13px', { lineHeight: '18px', letterSpacing: '0em', fontWeight: '400' }],
        'label-lg': ['14px', { lineHeight: '20px', letterSpacing: '0em', fontWeight: '500' }],
        'label-md': ['13px', { lineHeight: '18px', letterSpacing: '0em', fontWeight: '500' }],
        'label-sm': ['12px', { lineHeight: '16px', letterSpacing: '0.01em', fontWeight: '500' }],
        'mono-sm': ['12px', { lineHeight: '16px', letterSpacing: '0em', fontWeight: '500' }],
      },
      transitionDuration: {
        'state-change': '100ms',
      },
      transitionDelay: {
        'state-change': '0ms',
      },
      transitionTimingFunction: {
        'state-change': 'ease-out',
      },
    },
  },
};
if (typeof module !== 'undefined') module.exports = globalThis.tailwind.config;

module.exports.content = ['./templates/**/*.html', './static/js/*.js'];
module.exports.plugins = [require('@tailwindcss/forms')];
