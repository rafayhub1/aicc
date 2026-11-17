---
name: app-ui-appearance
overview: "Modernize the AICC UI across the app and add a persistent Appearance setting with System, Light, and Dark modes. The visual direction will be expressive but still suitable for a university companion: layered surfaces, restrained gradients, clearer hierarchy, and consistent interaction states."
todos:
  - id: appearance-state
    content: Add persistent System/Light/Dark theme-mode provider and light/dark app themes.
    status: completed
  - id: appearance-screen
    content: Add an Appearance destination and selector in the navigation drawer.
    status: completed
  - id: modernize-components
    content: Make shared widgets semantic-color aware and refine interaction states.
    status: completed
  - id: modernize-screens
    content: Apply the modern adaptive visual system to key user-facing screens.
    status: completed
  - id: verify-appearance
    content: Add focused tests and verify light/dark behavior with analysis and phone testing.
    status: completed
isProject: false
---

# AICC UI/UX and Appearance Refresh

## Appearance foundation
- Add `ThemeMode` state backed by `SharedPreferences` in a new provider, defaulting to the device setting.
- Split [`aicc/lib/core/theme.dart`](e:/FYP/aicc/lib/core/theme.dart) into shared design tokens plus complete light and dark `ThemeData`; preserve AICC navy and green as brand colors, while making surfaces, text, borders, chips, dialogs, inputs, loading states, and navigation adapt correctly.
- Wire `theme`, `darkTheme`, and `themeMode` into [`aicc/lib/app.dart`](e:/FYP/aicc/lib/app.dart) so an appearance change redraws the entire app immediately and survives restart.

## Appearance settings
- Add an Appearance screen reachable from the drawer in [`aicc/lib/screens/shell/main_shell.dart`](e:/FYP/aicc/lib/screens/shell/main_shell.dart).
- Provide System default, Light, and Dark choices with an active checkmark, short explanation, and live preview cards; persist the selected mode.
- Keep Logout visually separate at the bottom and add the new drawer destination without changing existing core destinations.

## Modern UI pass
- Refine shared components in `lib/widgets/` first (`app_card`, `app_button`, `app_text_field`, status, empty, error, skeleton, banners) for adaptive surfaces, contrast, touch feedback, and consistent spacing.
- Refresh the highest-traffic screens—splash/auth, drawer shell, Home, Chat, Notifications, History, and Teacher Tracking—to use the modern surface hierarchy, branded gradients, adaptive icons/text, and clearer empty/loading/error states.
- Replace hard-coded white, black, muted, and border colors in these screens with semantic theme colors so no screen becomes unreadable in dark mode.
- Retain existing business logic, Firebase/API calls, routes, and accessibility labels; this is a presentation and theme-management pass only.

## Verification
- Add unit/widget coverage for saved theme-mode parsing and the Appearance options.
- Run Flutter analysis and focused tests, then verify on the phone: System follows device, Light/Dark changes instantly, restart preserves selection, and Home/Chat/Notifications remain legible in both themes.