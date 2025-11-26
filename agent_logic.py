import google.generativeai as genai
async def get_summary(text):
    model = genai.GenerativeModel("gemini-2.5-flash")
    chat = model.start_chat(history=[])

    instructions = (
        "You are an expert study assistant. Your goal is to create clear, "
        "concise, and structured study notes from the provided text. Use "
        "markdown formatting, bullet points, and bold text to highlight "
        "key concepts. Output the summary directly."
    )

    try:
        # Truncate text if it's too long for context window (simplified handling)
        # Realistically, we might need chunking, but for this demo we'll assume
        # it fits or user uploads small PDFs.
        truncated_text = text[:20000]  # approx limit safeguard

        prompt = (
            f"{instructions}\n\n"
            f"Here is the text to summarize:\n\n"
            f"{truncated_text}"
        )

        response = await chat.send_message_async(prompt)
        return response.text
    except Exception as e:
        return f"Error generating summary: {str(e)}"


async def get_quiz(text):
    model = genai.GenerativeModel("gemini-2.5-flash")
    chat = model.start_chat(history=[])
    instructions = (
        "You are a professor creating a quiz for your students. Based on the "
        "provided text, generate a quiz with 5 mixed questions (Multiple "
        "Choice and True/False). Format it clearly. Do not provide the "
        "answers immediately after each question. Provide an Answer Key at "
        "the very end of the output."
    )

    try:
        truncated_text = text[:20000]
        prompt = (
            f"{instructions}\n\nCreate a quiz based on the following text:\n\n"
            f"{truncated_text}"
        )


        response = await chat.send_message_async(prompt)

        return response.text
    except Exception as e:
        return f"Error generating quiz: {str(e)}"