/**
 * Copyright (c) 2023-present Plane Software, Inc. and contributors
 * SPDX-License-Identifier: AGPL-3.0-only
 * See the LICENSE file for details.
 */

// plane imports
import type { TOAuthConfigs } from "@plane/types";
// local imports
import { useCoreOAuthConfig } from "./core";
import { useExtendedOAuthConfig } from "./extended";

const orderOAuthOptions = (options: TOAuthConfigs["oAuthOptions"]) => {
  const ms365Index = options.findIndex((option) => option.id === "ms365");
  const oidcIndex = options.findIndex((option) => option.id === "oidc");

  if (ms365Index === -1 || oidcIndex === -1 || ms365Index === oidcIndex - 1) return options;

  const orderedOptions = [...options];
  const [ms365Option] = orderedOptions.splice(ms365Index, 1);
  const nextOIDCIndex = orderedOptions.findIndex((option) => option.id === "oidc");
  orderedOptions.splice(nextOIDCIndex, 0, ms365Option);
  return orderedOptions;
};

export const useOAuthConfig = (oauthActionText: string = "Continue"): TOAuthConfigs => {
  const coreOAuthConfig = useCoreOAuthConfig(oauthActionText);
  const extendedOAuthConfig = useExtendedOAuthConfig(oauthActionText);
  return {
    isOAuthEnabled: coreOAuthConfig.isOAuthEnabled || extendedOAuthConfig.isOAuthEnabled,
    oAuthOptions: orderOAuthOptions([...coreOAuthConfig.oAuthOptions, ...extendedOAuthConfig.oAuthOptions]),
  };
};
