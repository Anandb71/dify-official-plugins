# Stability AI Tool

## Overview

Stability offers a suite of AI tools and models focused on generative media. It provides capabilities for creating images, audio, and video content from text prompts or other inputs. The suite includes various generative models specializing in different artistic styles and media types.

## Configuration

### 1. Create a Comfy API key

Create a [Comfy API key](https://platform.comfy.org/profile/api-keys) and add credits to the same workspace. Stability image and 3D APIs leave `api.stability.ai` on December 10, 2026 ([customer notice](https://kb.stability.ai/knowledge-base/transitioning-stability-ai-image-3d-api-endpoints-to-comfyui), [Comfy migration reference](https://comfy.org/stability/)). Stability keys and remaining credits do not transfer to Comfy.

This plugin defaults to `https://stability.comfy.org` and sends Bearer authentication. The optional API base URL keeps custom endpoints available. Set it to `https://api.stability.ai` with a matching legacy key if you need the old service before the shutdown.

Comfy does not support `/v1/user/account`, so saving a Comfy or custom credential checks that a key is present. The first generation request verifies authentication and credits. Only the explicit legacy Stability endpoint uses account validation.

Core and SD3.5 generation are supported, with one image per request. Saved workflows using `sd3` and `sd3-turbo` now select `sd3.5-large` and `sd3.5-large-turbo`, respectively. New workflows can select SD3.5 Medium, Large or Large Turbo. The blob response remains a PNG.

### 2. Get Stability tools from Plugin Marketplace
The Stability tools could be found at the Plugin Marketplace, please install it first.

### 3. On the Dify navigation page, click `Tools > Stability > Authorize` and fill in the API key.

![](./_assets/stability_1.PNG)

### 4. You can use the Stability tool in the following application types.

![](./_assets/stability_2.PNG)

#### Chatflow / Workflow applications
Both Chatflow and Workflow applications support the Stability tool node.

#### Agent applications
Add the Stability tool in the Agent application, then enter the short text to call this tool and get the image.