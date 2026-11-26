from agents import build_search_agent, build_reader_agent, writer_chain , critic_chain

def run_research_pipeline(topic: str) -> dict:
     
     state={}

     print("\n"+" ="*50)
     print("Step 1: Search Agent is working...")
     print("="*50)

     search_agent = build_search_agent() 
     search_result=search_agent.invoke({
               "messages": [("user", f"Find recent , reliable and detailed information about {topic}")]
     })
     state["search_result"]=search_result['messages'][-1].content

     print("\n Search Result: ",state['search_result'])


     print("\n"+" ="*50)
     print("Step 2: Reader Agent is working...")
     print("="*50)

     reader_agent = build_reader_agent()
     reader_result=reader_agent.invoke({
          "messages": [("user",
            f"Based on the following search results about '{topic}', "
            f"pick the most relevant URL and scrape it for deeper content.\n\n"
            f"Search Results:\n{state['search_result'][:800]}"
        )]
     })
     state["Scraped_Content"]=reader_result['messages'][-1].content

     print("\n Scraped Content: ",state['Scraped_Content'])


     print("\n"+" ="*50)
     print("Step 3: Writer Agent is working for report ...")
     print("="*50)

     research_combined=(
        
          
          f"SEARCH RESULTS:\n{state['search_result']}\n\n"
          f"SCRAPED CONTENT:\n{state['Scraped_Content']}"
     )

     state["report"]= writer_chain.invoke({
            "topic": topic,
            "research": research_combined


     })

     print("\n Generated Report: ",state['report'])


     print("\n"+" ="*50)
     print("Step 4: Critic Agent is working for report evaluation ...")
     print("="*50)

     state["Feedback"]=critic_chain.invoke({
            "report": state['report']
        })
     print("\n Critic Report: ",state['Feedback'])


     return state


if __name__ == "__main__":
     topic=input("\n Enter a research topic: ")
     run_research_pipeline(topic)
