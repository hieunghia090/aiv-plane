/**
 * Copyright (c) 2023-present Plane Software, Inc. and contributors
 * SPDX-License-Identifier: AGPL-3.0-only
 * See the LICENSE file for details.
 */

import { useState } from "react";
import { isEmpty } from "lodash-es";
import Link from "next/link";
import { useForm } from "react-hook-form";
// plane internal packages
import { API_BASE_URL } from "@plane/constants";
import { Button, getButtonStyling } from "@plane/propel/button";
import { TOAST_TYPE, setToast } from "@plane/propel/toast";
import type {
  IFormattedInstanceConfiguration,
  TInstanceMicrosoft365SSOAuthenticationConfigurationKeys,
} from "@plane/types";
// components
import { CodeBlock } from "@/components/common/code-block";
import { ConfirmDiscardModal } from "@/components/common/confirm-discard-modal";
import type { TControllerInputFormField } from "@/components/common/controller-input";
import { ControllerInput } from "@/components/common/controller-input";
import type { TControllerSwitchFormField } from "@/components/common/controller-switch";
import { ControllerSwitch } from "@/components/common/controller-switch";
import type { TCopyField } from "@/components/common/copy-field";
import { CopyField } from "@/components/common/copy-field";
// hooks
import { useInstance } from "@/hooks/store";

type Props = {
  config: IFormattedInstanceConfiguration;
};

type Microsoft365SSOConfigFormValues = Record<TInstanceMicrosoft365SSOAuthenticationConfigurationKeys, string>;

export function InstanceMicrosoft365SSOConfigForm(props: Props) {
  const { config } = props;
  // states
  const [isDiscardChangesModalOpen, setIsDiscardChangesModalOpen] = useState(false);
  // store hooks
  const { updateInstanceConfigurations } = useInstance();
  // form data
  const {
    handleSubmit,
    control,
    reset,
    formState: { errors, isDirty, isSubmitting },
  } = useForm<Microsoft365SSOConfigFormValues>({
    defaultValues: {
      MS365_TENANT_ID: config["MS365_TENANT_ID"],
      MS365_CLIENT_ID: config["MS365_CLIENT_ID"],
      MS365_CLIENT_SECRET: config["MS365_CLIENT_SECRET"],
      MS365_SCOPES: config["MS365_SCOPES"] || "openid profile email",
      MS365_DISPLAY_NAME: config["MS365_DISPLAY_NAME"] || "Microsoft 365",
      ENABLE_MS365_SSO_SYNC: config["ENABLE_MS365_SSO_SYNC"] || "0",
    },
  });

  const originURL = !isEmpty(API_BASE_URL) ? API_BASE_URL : typeof window !== "undefined" ? window.location.origin : "";

  const MICROSOFT_365_FORM_FIELDS: TControllerInputFormField[] = [
    {
      key: "MS365_TENANT_ID",
      type: "text",
      label: "Tenant ID",
      description: "Use the tenant ID from your Microsoft Entra admin center.",
      placeholder: "00000000-0000-0000-0000-000000000000",
      error: Boolean(errors.MS365_TENANT_ID),
      required: true,
    },
    {
      key: "MS365_CLIENT_ID",
      type: "text",
      label: "Client ID",
      description: (
        <>
          You will get this from your{" "}
          <a
            tabIndex={-1}
            href="https://entra.microsoft.com/#view/Microsoft_AAD_RegisteredApps/ApplicationsListBlade"
            target="_blank"
            className="text-accent-primary hover:underline"
            rel="noreferrer"
          >
            Microsoft Entra app registration.
          </a>
        </>
      ),
      placeholder: "11111111-1111-1111-1111-111111111111",
      error: Boolean(errors.MS365_CLIENT_ID),
      required: true,
    },
    {
      key: "MS365_CLIENT_SECRET",
      type: "password",
      label: "Client secret",
      description: "Create this under Certificates and secrets in your Microsoft Entra app registration.",
      placeholder: "Client secret value",
      error: Boolean(errors.MS365_CLIENT_SECRET),
      required: true,
    },
    {
      key: "MS365_SCOPES",
      type: "text",
      label: "Scopes",
      description: "Use OpenID Connect scopes required for user sign-in.",
      placeholder: "openid profile email",
      error: Boolean(errors.MS365_SCOPES),
      required: true,
    },
    {
      key: "MS365_DISPLAY_NAME",
      type: "text",
      label: "Display name",
      description: "This name appears on the login button.",
      placeholder: "Microsoft 365",
      error: Boolean(errors.MS365_DISPLAY_NAME),
      required: true,
    },
  ];

  const MICROSOFT_365_FORM_SWITCH_FIELD: TControllerSwitchFormField<Microsoft365SSOConfigFormValues> = {
    name: "ENABLE_MS365_SSO_SYNC",
    label: "Microsoft 365 SSO",
  };

  const MICROSOFT_365_SERVICE_FIELD: TCopyField[] = [
    {
      key: "Callback_URI",
      label: "Callback URI",
      url: `${originURL}/auth/ms365/callback/`,
      description: (
        <>
          Paste this into your <CodeBlock darkerShade>Redirect URI</CodeBlock> for the web platform in Microsoft Entra.
        </>
      ),
    },
  ];

  const onSubmit = async (formData: Microsoft365SSOConfigFormValues) => {
    const payload: Partial<Microsoft365SSOConfigFormValues> = { ...formData };

    try {
      const response = await updateInstanceConfigurations(payload);
      setToast({
        type: TOAST_TYPE.SUCCESS,
        title: "Done!",
        message: "Your Microsoft 365 SSO authentication is configured. You should test it now.",
      });
      reset({
        MS365_TENANT_ID: response.find((item) => item.key === "MS365_TENANT_ID")?.value,
        MS365_CLIENT_ID: response.find((item) => item.key === "MS365_CLIENT_ID")?.value,
        MS365_CLIENT_SECRET: response.find((item) => item.key === "MS365_CLIENT_SECRET")?.value,
        MS365_SCOPES: response.find((item) => item.key === "MS365_SCOPES")?.value,
        MS365_DISPLAY_NAME: response.find((item) => item.key === "MS365_DISPLAY_NAME")?.value,
        ENABLE_MS365_SSO_SYNC: response.find((item) => item.key === "ENABLE_MS365_SSO_SYNC")?.value,
      });
    } catch (err) {
      console.error(err);
    }
  };

  const handleGoBack = (e: React.MouseEvent<HTMLAnchorElement, MouseEvent>) => {
    if (isDirty) {
      e.preventDefault();
      setIsDiscardChangesModalOpen(true);
    }
  };

  return (
    <>
      <ConfirmDiscardModal
        isOpen={isDiscardChangesModalOpen}
        onDiscardHref="/authentication"
        handleClose={() => setIsDiscardChangesModalOpen(false)}
      />
      <div className="flex flex-col gap-8">
        <div className="grid w-full grid-cols-2 gap-x-12 gap-y-8">
          <div className="col-span-2 flex flex-col gap-y-4 pt-1 md:col-span-1">
            <div className="pt-2.5 text-18 font-medium">Microsoft-provided details for Plane</div>
            {MICROSOFT_365_FORM_FIELDS.map((field) => (
              <ControllerInput
                key={field.key}
                control={control}
                type={field.type}
                name={field.key}
                label={field.label}
                description={field.description}
                placeholder={field.placeholder}
                error={field.error}
                required={field.required}
              />
            ))}
            <ControllerSwitch control={control} field={MICROSOFT_365_FORM_SWITCH_FIELD} />
            <div className="flex flex-col gap-1 pt-4">
              <div className="flex items-center gap-4">
                <Button
                  variant="primary"
                  size="lg"
                  onClick={(e) => void handleSubmit(onSubmit)(e)}
                  loading={isSubmitting}
                  disabled={!isDirty}
                >
                  {isSubmitting ? "Saving" : "Save changes"}
                </Button>
                <Link href="/authentication" className={getButtonStyling("secondary", "lg")} onClick={handleGoBack}>
                  Go back
                </Link>
              </div>
            </div>
          </div>
          <div className="col-span-2 md:col-span-1">
            <div className="flex flex-col gap-y-4 rounded-lg bg-layer-1 px-6 pt-1.5 pb-4">
              <div className="pt-2 text-18 font-medium">Plane-provided details for Microsoft Entra</div>
              {MICROSOFT_365_SERVICE_FIELD.map((field) => (
                <CopyField key={field.key} label={field.label} url={field.url} description={field.description} />
              ))}
            </div>
          </div>
        </div>
      </div>
    </>
  );
}
