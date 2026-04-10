import { createContext, useContext, ReactNode } from "react";

interface AppConfig {
  apiUrl: string;
  appName: string;
  environment: "development" | "staging" | "production";
}

const defaultConfig: AppConfig = {
  apiUrl: import.meta.env.VITE_API_URL || "http://localhost:8000",
  appName: import.meta.env.VITE_APP_NAME || "FamilyTree SaaS",
  environment: (import.meta.env.MODE || "development") as AppConfig["environment"],
};

const ConfigContext = createContext<AppConfig | undefined>(undefined);

interface ConfigProviderProps {
  children: ReactNode;
}

export function ConfigProvider({ children }: ConfigProviderProps) {
  return (
    <ConfigContext.Provider value={defaultConfig}>
      {children}
    </ConfigContext.Provider>
  );
}

export function useConfig() {
  const context = useContext(ConfigContext);
  if (context === undefined) {
    throw new Error("useConfig must be used within a ConfigProvider");
  }
  return context;
}
