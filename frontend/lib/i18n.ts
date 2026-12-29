export type Lang = "en" | "hi";

const dict = {
  en: {
    appName: "DukaanFlow",
    tagline: "Your Business Speaks. AI Gets the Work Done.",
    dashboard: "Dashboard",
    assistant: "Assistant",
    orders: "Orders",
    inventory: "Inventory",
    customers: "Customers",
    payments: "Payments",
    reminders: "Reminders",
    insights: "Insights",
    settings: "Settings",
    login: "Log in",
    register: "Create account",
    logout: "Log out",
    todaySales: "Today's sales",
    todayOrders: "Today's orders",
    pendingOrders: "Pending orders",
    lowStock: "Low-stock products",
    outstanding: "Outstanding payments",
    confirm: "Confirm",
    cancel: "Cancel",
    save: "Save",
    demoBanner: "Demo mode: the assistant is using a labeled rule-based fallback, not a live AI API.",
    liveBanner: "Live AI provider is configured.",
  },
  hi: {
    appName: "दुकानफ्लो",
    tagline: "आपका व्यापार बोले। AI काम पूरा करे।",
    dashboard: "डैशबोर्ड",
    assistant: "सहायक",
    orders: "ऑर्डर",
    inventory: "स्टॉक",
    customers: "ग्राहक",
    payments: "भुगतान",
    reminders: "रिमाइंडर",
    insights: "जानकारी",
    settings: "सेटिंग्स",
    login: "लॉग इन",
    register: "खाता बनाएँ",
    logout: "लॉग आउट",
    todaySales: "आज की बिक्री",
    todayOrders: "आज के ऑर्डर",
    pendingOrders: "लंबित ऑर्डर",
    lowStock: "कम स्टॉक",
    outstanding: "बकाया भुगतान",
    confirm: "पुष्टि करें",
    cancel: "रद्द करें",
    save: "सहेजें",
    demoBanner: "डेमो मोड: सहायक लाइव AI API नहीं, बल्कि चिह्नित नियम-आधारित विकल्प उपयोग कर रहा है।",
    liveBanner: "लाइव AI प्रदाता कॉन्फ़िगर है।",
  },
} as const;

export function t(lang: Lang, key: keyof typeof dict.en): string {
  return dict[lang][key] || dict.en[key];
}

export function getStoredLang(): Lang {
  if (typeof window === "undefined") return "en";
  const value = localStorage.getItem("dukaanflow_lang");
  return value === "hi" ? "hi" : "en";
}

export function setStoredLang(lang: Lang) {
  localStorage.setItem("dukaanflow_lang", lang);
}
