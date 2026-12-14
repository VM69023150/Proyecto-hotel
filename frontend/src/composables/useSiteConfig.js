import { ref, computed } from "vue";
import { fetchConfig } from "@/services/configService";
import defaultLogo from "@/assets/img/logo.png";

const backendUrl = import.meta.env.VITE_BACKEND_URL || "http://127.0.0.1:8000";

const siteConfig = ref({});
const isLoaded = ref(false);
let pendingPromise = null;

export const resolveLogoUrl = (rawLogoUrl) => {
  if (!rawLogoUrl) return defaultLogo;
  if (/^https?:\/\//i.test(rawLogoUrl)) return rawLogoUrl;
  return `${backendUrl}${rawLogoUrl}`;
};

export const useSiteConfig = () => {
  const logoUrl = computed(() => resolveLogoUrl(siteConfig.value?.logo_url));
  const hotelName = computed(() => siteConfig.value?.hotel_name || "ADSO Hotel");

  const handleLogoError = (event) => {
    if (event?.target && event.target.src !== defaultLogo) {
      event.target.src = defaultLogo;
    }
  };

  const setSiteConfig = (updated) => {
    if (updated && typeof updated === "object") {
      siteConfig.value = { ...siteConfig.value, ...updated };
      isLoaded.value = true;
    }
  };

  const loadSiteConfig = async (force = false) => {
    if (isLoaded.value && !force) return siteConfig.value;
    if (pendingPromise && !force) return pendingPromise;

    pendingPromise = fetchConfig()
      .then((data) => {
        if (data) {
          siteConfig.value = data;
          isLoaded.value = true;
        }
        return siteConfig.value;
      })
      .catch((error) => {
        console.error("Error al cargar configuración global:", error);
        return siteConfig.value;
      })
      .finally(() => {
        pendingPromise = null;
      });

    return pendingPromise;
  };

  return {
    siteConfig,
    logoUrl,
    hotelName,
    handleLogoError,
    loadSiteConfig,
    setSiteConfig,
  };
};
