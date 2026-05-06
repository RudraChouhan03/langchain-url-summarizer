import validators                                                              # checks whether entered URL is valid or not
import streamlit as st                                                           # library for creating web applications
import re                                                                        # regular expressions for extracting video ID from URL
from langchain.prompts import PromptTemplate                                     # helps create structured prompts for LLMs dynamically
from langchain_groq import ChatGroq                                              # connects LangChain with Groq LLM API
from langchain.chains.summarize import load_summarize_chain                      # creates a summarization pipeline using an LLM
from langchain_community.document_loaders import UnstructuredURLLoader           # extracts text content from websites
from youtube_transcript_api import YouTubeTranscriptApi                          # fetches YouTube transcripts without pytube dependency
from langchain.schema import Document                                             # LangChain Document object to wrap raw text

# ---------------- STREAMLIT APPLICATION UI ----------------

st.set_page_config(
    page_title="LangChain: Summarize Text From YT or Website",                  # title shown in browser tab
    page_icon="🦜"                                                               # emoji icon shown in browser tab
)

st.title("🦜 LangChain: Summarize Text From YT or Website")                     # main title shown on webpage
st.subheader('Summarize URL')                                                    # smaller subtitle below main title

# ---------------- SIDEBAR SECTION ----------------

with st.sidebar:                                                                 # everything inside this block appears in the Streamlit sidebar
    groq_api_key = st.text_input(
        "Groq API Key",                                                          # label for the input field
        value="",                                                                # field is empty initially
        type="password"                                                          # hides typed characters for security
    )

generic_url = st.text_input(
    "URL",                                                                       # label for the URL input field
    label_visibility="collapsed"                                                 # hides the label; only the input box is visible
)

if not groq_api_key:                                                             # check whether API key has been entered
    st.info("Please enter Groq API Key")                                         # show info message if API key is missing
    st.stop()                                                                    # stop execution until API key is provided

# ---------------- INITIALIZE LLM MODEL ----------------

llm = ChatGroq(
    model="llama-3.1-8b-instant",                                               # Groq-hosted LLaMA model used for summarization
    groq_api_key=groq_api_key                                                   # passes user API key to connect with Groq servers
)

# ---------------- CREATE PROMPT TEMPLATE ----------------

prompt_template = """
Provide a summary of the following content in 300 words:
Content:{text}

"""                                                                              # {text} is a placeholder replaced by actual extracted content

prompt = PromptTemplate(
    template=prompt_template,                                                    # tells LangChain which template to use
    input_variables=["text"]                                                     # this template expects one variable named "text"
)

# ---------------- BUTTON ACTION ----------------

if st.button("Summarize the Content from YT or Website"):                       # code inside runs only when user clicks this button

    # ---------------- INPUT VALIDATION ----------------

    if not groq_api_key.strip() or not generic_url.strip():                     # check if API key or URL is empty; strip() removes leading/trailing spaces
        st.error("Please provide the information to get started")               # display error if either field is empty

    elif not validators.url(generic_url):                                       # validators.url() checks if entered text is a properly formatted URL
        st.error("Please enter a valid URL. It can be a YT video URL or website URL")  # show error if URL format is invalid

    else:                                                                        # all validations passed; proceed with summarization
        try:                                                                     # try block handles runtime errors safely
            with st.spinner("Waiting..."):                                      # show loading spinner while content is being processed

                # ---------------- LOAD DOCUMENTS ----------------

                if "youtube.com" in generic_url or "youtu.be" in generic_url:  # check if URL is a YouTube link (handles both full and short URLs)

                    video_id_match = re.search(
                        r"(?:v=|youtu\.be/)([a-zA-Z0-9_-]{11})",               # regex pattern to extract the 11-character YouTube video ID
                        generic_url
                    )

                    if not video_id_match:                                      # if no video ID found, the URL format is unsupported
                        st.error("Could not extract video ID from the URL.")    # show error to user
                        st.stop()                                               # stop further execution

                    video_id = video_id_match.group(1)                         # extract the matched video ID string from the regex result

                    ytt_api = YouTubeTranscriptApi()                           # create instance (required in v1.0+)
                    transcript_data = ytt_api.list(video_id)                   # list all available transcripts for the video (all languages)

                    first_transcript = next(iter(transcript_data))             # grab the first available transcript regardless of language
                    fetched = first_transcript.fetch()                         # fetch the actual transcript content from YouTube
                    transcript_text = " ".join([part.text for part in fetched]) # join all transcript parts into a single string
                    transcript_text = transcript_text.encode("ascii", "ignore").decode("ascii")   # remove non-ASCII characters (emojis, special symbols) that break Groq's HTTP headers
                    
                    st.info(f"Transcript found in language: {first_transcript.language} ({first_transcript.language_code})")  # show detected language to user

                    docs = [Document(page_content=transcript_text)]            # wrap transcript text in a LangChain Document object (expected by chain)

                else:                                                           # URL is not YouTube; treat it as a regular website
                    loader = UnstructuredURLLoader(
                        urls=[generic_url],                                     # pass the website URL as a list
                        ssl_verify=False,                                       # disables SSL verification for sites with certificate issues
                        headers={
                            "User-Agent":
                            "Mozilla/5.0 (Macintosh; Intel Mac OS X 13_5_1) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/116.0.0.0 Safari/537.36"
                        }                                                       # mimics a real browser request; some websites block non-browser requests
                    )
                    docs = loader.load()                                        # load and return list of Document objects from the website

                # ---------------- CREATE SUMMARIZATION CHAIN ----------------

                chain = load_summarize_chain(
                    llm,                                                        # LLM model used to generate the summary
                    chain_type="stuff",                                         # "stuff" combines all text and sends it in one prompt to the LLM
                    prompt=prompt                                               # custom prompt template defined earlier
                )

                output_summary = chain.run(docs)                               # pass document content to LLM; returns generated summary text

                st.success(output_summary)                                     # display the summary inside a green success box on the webpage

        except Exception as e:                                                  # catch any unexpected runtime error
            st.exception(e)                                                     # display full error traceback in the Streamlit app for debugging