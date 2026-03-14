# import torch
# from PIL import Image
# from diffusers import StableDiffusionControlNetImg2ImgPipeline, ControlNetModel, DDIMScheduler
# from diffusers.utils import load_image

# # Choose safe dtype for MPS
# torch_dtype = torch.float32

# # Set device
# device = "mps" if torch.backends.mps.is_available() else "cpu"

# # Load controlnet
# controlnet = ControlNetModel.from_pretrained(
#     "DionTimmer/controlnet_qrcode-control_v1p_sd15",
#     torch_dtype=torch_dtype
# )

# # Load pipeline
# pipe = StableDiffusionControlNetImg2ImgPipeline.from_pretrained(
#     "runwayml/stable-diffusion-v1-5",
#     controlnet=controlnet,
#     safety_checker=None,
#     torch_dtype=torch_dtype,
# )

# # Move all components to correct device manually
# pipe.scheduler = DDIMScheduler.from_config(pipe.scheduler.config)
# pipe.to(device)
# pipe.text_encoder.to(device)  # ⬅️ This is the missing fix
# pipe.vae.to(device)
# pipe.unet.to(device)
# pipe.controlnet.to(device)

# def resize_for_condition_image(input_image: Image.Image, resolution: int) -> Image.Image:
#     input_image = input_image.convert("RGB")
#     W, H = input_image.size
#     scale = float(resolution) / min(H, W)
#     H = int(round((H * scale) / 64.0)) * 64
#     W = int(round((W * scale) / 64.0)) * 64
#     return input_image.resize((W, H), resample=Image.LANCZOS)

# # Load images
# source_image = load_image("runtime/generated/qr-code.png")
# init_image = Image.new("RGB", (1024, 1024), (255, 255, 255))  # blank canvas

# # Resize
# condition_image = resize_for_condition_image(source_image, 768)
# init_image = resize_for_condition_image(init_image, 768)

# # Run pipeline
# generator = torch.manual_seed(123121231)
# output = pipe(
#     prompt="a billboard in NYC with a qrcode",
#     negative_prompt="ugly, disfigured, low quality, blurry, nsfw",
#     image=init_image,
#     control_image=condition_image,
#     width=1024,
#     height=1024,
#     guidance_scale=20,
#     controlnet_conditioning_scale=1.5,
#     generator=generator,
#     strength=0.9,
#     num_inference_steps=150,
# )

# output.images[0].save("qr_output.png")
# print("✅ Generation complete. Image saved to qr_output.png")
