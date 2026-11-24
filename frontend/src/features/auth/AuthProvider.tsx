"use client";

import { createContext, useCallback, useContext, useEffect, useReducer, useRef } from "react";
import { OwnAccount, onIdentityChange, readOwnAccount, logoutPublicSession } from "./publicSession";
import { RequestFailure } from "./otpRequests";

type AuthState = {
  phase: "bootstrapping" | "anonymous" | "authenticated_incomplete" | "authenticated_complete" | "signing_out" | "unavailable";
  account: OwnAccount | null;
  message: string;
};
type Action = { type: "start" | "signing-out" | "signed-out" | "identity-lost" } |
  { type: "ready"; account: OwnAccount } | { type: "failed" | "signout-failed"; failure: unknown };
const initialState: AuthState = { phase: "bootstrapping", account: null, message: "" };

function reducer(state: AuthState, action: Action): AuthState {
  if (state.phase === "signing_out" && ["start", "ready", "failed", "identity-lost"].includes(action.type)) return state;
  if (action.type === "signing-out") return { phase: "signing_out", account: null, message: "" };
  if (action.type === "signed-out") return { phase: "anonymous", account: null, message: "" };
  if (action.type === "identity-lost") return { phase: "anonymous", account: null,
    message: "هویت نشست تغییر کرده است. دوباره وارد شوید." };
  if (action.type === "start") return initialState;
  if (action.type === "ready") return {
    phase: action.account.profile_complete ? "authenticated_complete" : "authenticated_incomplete",
    account: action.account, message: "",
  };
  if (action.type !== "failed" && action.type !== "signout-failed") return state;
  return {
    phase: action.failure instanceof RequestFailure && action.failure.status === 401 ? "anonymous" : "unavailable",
    account: null,
    message: action.failure instanceof RequestFailure ? action.failure.message : "سرویس موقتاً در دسترس نیست.",
  };
}

type Authentication = AuthState & {
  restore: () => Promise<OwnAccount>;
  acceptProfile: (account: OwnAccount) => void;
  reject: (failure: unknown) => void;
  signOut: () => Promise<void>;
};
const AuthContext = createContext<Authentication | null>(null);

// One provider spans public and protected navigation. Views explicitly restore
// through the existing single-flight session module; no identity enters SSR props.
export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [state, dispatch] = useReducer(reducer, initialState);
  const restoration = useRef(0);
  const restore = useCallback(async () => {
    const attempt = ++restoration.current;
    dispatch({ type: "start" });
    try {
      const account = await readOwnAccount();
      if (attempt !== restoration.current)
        throw new RequestFailure(401, "هویت نشست تغییر کرده است. دوباره وارد شوید.", "IDENTITY_CHANGED");
      dispatch({ type: "ready", account });
      return account;
    } catch (failure) {
      if (attempt === restoration.current) dispatch({ type: "failed", failure });
      throw failure;
    }
  }, []);
  const acceptProfile = useCallback((account: OwnAccount) => {
    restoration.current++;
    dispatch({ type: "ready", account });
  }, []);
  const reject = useCallback((failure: unknown) => dispatch({ type: "failed", failure }), []);
  const signOut = useCallback(async () => {
    restoration.current++;
    dispatch({ type: "signing-out" });
    try {
      await logoutPublicSession(state.account?.id);
      dispatch({ type: "signed-out" });
    } catch (failure) {
      const detail = failure instanceof RequestFailure ? failure.message : "سرویس موقتاً در دسترس نیست.";
      dispatch({ type: "signout-failed", failure: new RequestFailure(
        failure instanceof RequestFailure ? failure.status : 503,
        `خروج از نشست در سرور تأیید نشد. ${detail}`) });
      throw failure;
    }
  }, [state.account?.id]);
  useEffect(() => onIdentityChange(() => {
    restoration.current++;
    dispatch({ type: "identity-lost" });
  }), []);
  return <AuthContext.Provider value={{ ...state, restore, acceptProfile, reject, signOut }}>{children}</AuthContext.Provider>;
}

export function useAuthentication(): Authentication {
  const context = useContext(AuthContext);
  if (!context) throw new Error("Authentication provider is missing");
  return context;
}
