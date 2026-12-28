/// Public Railway URL of aicc-data-service, without a trailing slash.
/// The login screen can override this and save it on the device.
const String kDefaultApiBaseUrl = 'https://aicc-data-service.onrender.com';

/// Previous host. Railway now returns "Application not found" for every path.
const String kRetiredApiBaseUrl = 'https://aicc-production-3dd7.up.railway.app';

const String kApiBaseUrlPrefsKey = 'api_base_url';
const String kSignupSuccessPrefsKey = 'signup_success';
const String kSpeakerEnabledPrefsKey = 'speaker_enabled';
const String kThemeModePrefsKey = 'theme_mode';
