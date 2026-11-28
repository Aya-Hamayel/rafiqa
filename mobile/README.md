# Mobile app (Flutter)

Create the Flutter project inside this folder:

```bash
cd rafiqa
flutter create --org com.rafiqa --project-name rafiqa_app mobile
```

Suggested structure under `mobile/lib/`:

```
lib/
├── main.dart
├── core/            theme, routing, API client, localization (ar), secure storage
├── features/
│   ├── auth/
│   ├── onboarding/  profile and consent
│   ├── checkin/     daily check-in
│   ├── progress/    trends dashboard
│   ├── recommendations/
│   └── screening/   EPDS and the safety screen (shown when `safety_mode` is true)
└── shared/          reusable widgets
```

Start against the stateless backend endpoint `POST /recommendations/preview` (no database needed), or against mock JSON, so the app and backend can be built in parallel.
