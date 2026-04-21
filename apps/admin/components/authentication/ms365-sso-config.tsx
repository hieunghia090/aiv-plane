/**
 * Copyright (c) 2023-present Plane Software, Inc. and contributors
 * SPDX-License-Identifier: AGPL-3.0-only
 * See the LICENSE file for details.
 */

import { observer } from "mobx-react";
import Link from "next/link";
// icons
import { Settings2 } from "lucide-react";
// plane internal packages
import { getButtonStyling } from "@plane/propel/button";
import type { TInstanceAuthenticationMethodKeys } from "@plane/types";
import { ToggleSwitch } from "@plane/ui";
import { cn } from "@plane/utils";
// hooks
import { useInstance } from "@/hooks/store";

type Props = {
  disabled: boolean;
  updateConfig: (key: TInstanceAuthenticationMethodKeys, value: string) => void;
};

export const Microsoft365SSOConfiguration = observer(function Microsoft365SSOConfiguration(props: Props) {
  const { disabled, updateConfig } = props;
  // store
  const { formattedConfig } = useInstance();
  // derived values
  const microsoft365SSOConfig = formattedConfig?.IS_MS365_SSO_ENABLED ?? "";
  const microsoft365SSOConfigured =
    !!formattedConfig?.MS365_TENANT_ID && !!formattedConfig?.MS365_CLIENT_ID && !!formattedConfig?.MS365_CLIENT_SECRET;

  return (
    <>
      {microsoft365SSOConfigured ? (
        <div className="flex items-center gap-4">
          <Link href="/authentication/ms365" className={cn(getButtonStyling("link", "base"), "font-medium")}>
            Edit
          </Link>
          <ToggleSwitch
            value={Boolean(parseInt(microsoft365SSOConfig))}
            onChange={() => {
              if (Boolean(parseInt(microsoft365SSOConfig)) === true) {
                updateConfig("IS_MS365_SSO_ENABLED", "0");
              } else {
                updateConfig("IS_MS365_SSO_ENABLED", "1");
              }
            }}
            size="sm"
            disabled={disabled}
          />
        </div>
      ) : (
        <Link href="/authentication/ms365" className={cn(getButtonStyling("secondary", "base"), "text-tertiary")}>
          <Settings2 className="h-4 w-4 p-0.5 text-tertiary" />
          Configure
        </Link>
      )}
    </>
  );
});
